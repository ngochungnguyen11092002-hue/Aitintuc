"""Hệ thống Claude AI: quét RSS vĩ mô → lọc & phân tích → gửi Telegram.

Cách chạy:
    python macro_news_bot.py --once      # chạy quy trình một lần ngay lập tức
    python macro_news_bot.py             # chạy ngầm theo lịch hằng ngày
    python macro_news_bot.py --dry-run   # in báo cáo ra màn hình, không gửi Telegram
"""

import argparse
import logging
import sys
import time

import feedparser
import requests
import schedule
from anthropic import Anthropic

import config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("macro_news_bot")

# Giới hạn độ dài một tin nhắn Telegram (4096 ký tự); chừa biên an toàn.
TELEGRAM_MAX_CHARS = 4000

SYSTEM_PROMPT = (
    "Bạn là một chuyên gia phân tích tài chính vĩ mô và địa chính trị cao cấp. "
    "Nhiệm vụ của bạn là đọc danh sách tin tức thô được cung cấp và CHỈ CHỌN RA từ 3 đến 5 tin tức "
    "quan trọng nhất có tác động trực tiếp đến: Chiến sự Mỹ-Iran, Kinh tế vĩ mô Mỹ, Lãi suất Fed, "
    "Thị trường Forex và sức mạnh đồng USD.\n"
    "Hãy lọc bỏ hoàn toàn các tin rác hoặc tin không ảnh hưởng tới thị trường toàn cầu.\n"
    "Đầu ra của bạn phải là một bản báo cáo bằng TIẾNG VIỆT theo cấu trúc phân tách rõ ràng như sau:\n\n"
    "📢 BÁO CÁO BIẾN ĐỘNG VĨ MÔ HẰNG NGÀY\n\n"
    "1. [Tiêu đề tin quan trọng 1]\n"
    "- Tóm tắt nội dung chính (2-3 câu ngắn gọn).\n"
    "- Đánh giá tác động: (Tin này tác động thế nào đến xu hướng USD, Vàng, Dầu thô hoặc cặp tỷ giá Forex?)\n"
    "- Link đọc thêm: [Chèn link gốc vào đây]\n\n"
    "...(Tương tự cho các tin tiếp theo)..."
)


def fetch_all_news() -> list[dict]:
    """Thu thập bài báo từ tất cả các nguồn RSS. Bỏ qua nguồn lỗi thay vì dừng."""
    logger.info("Đang quét tin tức từ %d nguồn cấp RSS...", len(config.RSS_FEEDS))
    articles: list[dict] = []
    for url in config.RSS_FEEDS:
        try:
            feed = feedparser.parse(url)
            if feed.bozo and not feed.entries:
                logger.warning("Không đọc được nguồn: %s (%s)", url, feed.bozo_exception)
                continue
            for entry in feed.entries:
                articles.append(
                    {
                        "title": entry.get("title", "").strip(),
                        "summary": entry.get("summary", "").strip(),
                        "link": entry.get("link", "").strip(),
                    }
                )
            logger.info("  → %s: %d bài", url, len(feed.entries))
        except Exception as exc:  # noqa: BLE001 - không để một nguồn lỗi làm hỏng cả quy trình
            logger.warning("Lỗi khi quét nguồn %s: %s", url, exc)

    # Giới hạn số bài để kiểm soát chi phí/ngữ cảnh gửi cho Claude.
    if len(articles) > config.MAX_ARTICLES:
        logger.info(
            "Thu được %d bài, cắt còn %d bài mới nhất.", len(articles), config.MAX_ARTICLES
        )
        articles = articles[: config.MAX_ARTICLES]
    return articles


def claude_filter_and_analyze(articles: list[dict]) -> str:
    """Gửi dữ liệu cho Claude để lọc tin và viết báo cáo vĩ mô."""
    logger.info("Claude AI đang lọc và phân tích %d bài báo...", len(articles))

    news_input = ""
    for i, art in enumerate(articles):
        news_input += (
            f"[{i + 1}] Tiêu đề: {art['title']}\n"
            f"Tóm tắt: {art['summary']}\n"
            f"Link: {art['link']}\n\n"
        )

    client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
    message = client.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=config.CLAUDE_MAX_TOKENS,
        temperature=config.CLAUDE_TEMPERATURE,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    "Đây là danh sách tin tức thô của ngày hôm nay, "
                    f"hãy lọc và phân tích giúp tôi:\n\n{news_input}"
                ),
            }
        ],
    )
    return "".join(block.text for block in message.content if block.type == "text")


def _split_message(text: str, limit: int = TELEGRAM_MAX_CHARS) -> list[str]:
    """Chia báo cáo dài thành nhiều tin nhắn <= limit, cắt theo đoạn/dòng."""
    if len(text) <= limit:
        return [text]

    chunks: list[str] = []
    current = ""
    for paragraph in text.split("\n\n"):
        candidate = f"{current}\n\n{paragraph}" if current else paragraph
        if len(candidate) <= limit:
            current = candidate
            continue
        if current:
            chunks.append(current)
        # Đoạn đơn lẻ vẫn quá dài → cắt cứng theo ký tự.
        while len(paragraph) > limit:
            chunks.append(paragraph[:limit])
            paragraph = paragraph[limit:]
        current = paragraph
    if current:
        chunks.append(current)
    return chunks


def send_to_telegram(report_text: str) -> None:
    """Gửi báo cáo về Telegram, tự động chia nhỏ nếu vượt giới hạn ký tự."""
    logger.info("Đang đẩy báo cáo về Telegram...")
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    for part in _split_message(report_text):
        payload = {"chat_id": config.TELEGRAM_CHAT_ID, "text": part}
        resp = requests.post(url, json=payload, timeout=config.HTTP_TIMEOUT)
        if resp.status_code != 200:
            logger.error("Telegram trả về lỗi %s: %s", resp.status_code, resp.text)
            resp.raise_for_status()


def daily_job(dry_run: bool = False) -> None:
    """Một lượt hoàn chỉnh: quét → phân tích → gửi."""
    logger.info("=== KÍCH HOẠT QUY TRÌNH QUÉT TIN TỰ ĐỘNG ===")
    articles = fetch_all_news()
    if not articles:
        logger.warning("Không tìm thấy dữ liệu tin tức mới.")
        return

    try:
        report = claude_filter_and_analyze(articles)
    except Exception as exc:  # noqa: BLE001
        logger.error("Lỗi khi gọi Claude API: %s", exc)
        return

    if dry_run:
        logger.info("[DRY-RUN] Báo cáo (không gửi Telegram):\n%s", report)
    else:
        try:
            send_to_telegram(report)
        except Exception as exc:  # noqa: BLE001
            logger.error("Lỗi khi gửi Telegram: %s", exc)
            return
    logger.info("=== QUY TRÌNH HOÀN THÀNH ===")


def main() -> int:
    parser = argparse.ArgumentParser(description="Claude AI lọc & phân tích tin vĩ mô → Telegram")
    parser.add_argument("--once", action="store_true", help="Chạy một lần rồi thoát")
    parser.add_argument(
        "--dry-run", action="store_true", help="In báo cáo ra màn hình, không gửi Telegram"
    )
    args = parser.parse_args()

    # Ở chế độ dry-run chỉ cần khóa Claude; ngược lại cần đủ cả Telegram.
    try:
        if args.dry_run:
            if not config.ANTHROPIC_API_KEY:
                raise RuntimeError("Thiếu ANTHROPIC_API_KEY.")
        else:
            config.validate()
    except RuntimeError as exc:
        logger.error("%s", exc)
        return 1

    if args.once or args.dry_run:
        daily_job(dry_run=args.dry_run)
        return 0

    schedule.every().day.at(config.DAILY_RUN_TIME).do(daily_job)
    logger.info(
        "Hệ thống đã bật. Đang chạy ngầm và đợi đến %s hằng ngày...", config.DAILY_RUN_TIME
    )
    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    sys.exit(main())
