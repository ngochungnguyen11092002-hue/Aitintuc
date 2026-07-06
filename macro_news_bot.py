"""Hệ thống Claude AI: quét RSS vĩ mô → lọc & phân tích → gửi Telegram.

Cách chạy:
    python macro_news_bot.py --once      # chạy quy trình một lần ngay lập tức
    python macro_news_bot.py             # chạy ngầm theo lịch hằng ngày
    python macro_news_bot.py --dry-run   # in báo cáo ra màn hình, không gửi Telegram
"""

import argparse
import logging
import smtplib
import sys
import time
from email.message import EmailMessage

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
nhat_ky = logging.getLogger("macro_news_bot")

# Giới hạn độ dài một tin nhắn Telegram (4096 ký tự); chừa biên an toàn.
GIOI_HAN_KY_TU_TELEGRAM = 4000

LOI_NHAC_HE_THONG = (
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


def quet_tat_ca_tin() -> list[dict]:
    """Thu thập bài báo từ tất cả các nguồn RSS. Bỏ qua nguồn lỗi thay vì dừng."""
    nhat_ky.info("Đang quét tin tức từ %d nguồn cấp RSS...", len(config.RSS_FEEDS))
    danh_sach_bai: list[dict] = []
    for url in config.RSS_FEEDS:
        try:
            nguon = feedparser.parse(url)
            if nguon.bozo and not nguon.entries:
                nhat_ky.warning("Không đọc được nguồn: %s (%s)", url, nguon.bozo_exception)
                continue
            for muc in nguon.entries:
                danh_sach_bai.append(
                    {
                        "tieu_de": muc.get("title", "").strip(),
                        "tom_tat": muc.get("summary", "").strip(),
                        "lien_ket": muc.get("link", "").strip(),
                    }
                )
            nhat_ky.info("  → %s: %d bài", url, len(nguon.entries))
        except Exception as loi:  # noqa: BLE001 - không để một nguồn lỗi làm hỏng cả quy trình
            nhat_ky.warning("Lỗi khi quét nguồn %s: %s", url, loi)

    # Giới hạn số bài để kiểm soát chi phí/ngữ cảnh gửi cho Claude.
    if len(danh_sach_bai) > config.MAX_ARTICLES:
        nhat_ky.info(
            "Thu được %d bài, cắt còn %d bài mới nhất.",
            len(danh_sach_bai),
            config.MAX_ARTICLES,
        )
        danh_sach_bai = danh_sach_bai[: config.MAX_ARTICLES]
    return danh_sach_bai


def claude_loc_va_phan_tich(danh_sach_bai: list[dict]) -> str:
    """Gửi dữ liệu cho Claude để lọc tin và viết báo cáo vĩ mô."""
    nhat_ky.info("Claude AI đang lọc và phân tích %d bài báo...", len(danh_sach_bai))

    tin_dau_vao = ""
    for i, bai in enumerate(danh_sach_bai):
        tin_dau_vao += (
            f"[{i + 1}] Tiêu đề: {bai['tieu_de']}\n"
            f"Tóm tắt: {bai['tom_tat']}\n"
            f"Link: {bai['lien_ket']}\n\n"
        )

    khach = Anthropic(api_key=config.ANTHROPIC_API_KEY)
    phan_hoi = khach.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=config.CLAUDE_MAX_TOKENS,
        temperature=config.CLAUDE_TEMPERATURE,
        system=LOI_NHAC_HE_THONG,
        messages=[
            {
                "role": "user",
                "content": (
                    "Đây là danh sách tin tức thô của ngày hôm nay, "
                    f"hãy lọc và phân tích giúp tôi:\n\n{tin_dau_vao}"
                ),
            }
        ],
    )
    return "".join(khoi.text for khoi in phan_hoi.content if khoi.type == "text")


def _chia_tin_nhan(van_ban: str, gioi_han: int = GIOI_HAN_KY_TU_TELEGRAM) -> list[str]:
    """Chia báo cáo dài thành nhiều tin nhắn <= gioi_han, cắt theo đoạn/dòng."""
    if len(van_ban) <= gioi_han:
        return [van_ban]

    cac_phan: list[str] = []
    hien_tai = ""
    for doan in van_ban.split("\n\n"):
        ung_vien = f"{hien_tai}\n\n{doan}" if hien_tai else doan
        if len(ung_vien) <= gioi_han:
            hien_tai = ung_vien
            continue
        if hien_tai:
            cac_phan.append(hien_tai)
        # Đoạn đơn lẻ vẫn quá dài → cắt cứng theo ký tự.
        while len(doan) > gioi_han:
            cac_phan.append(doan[:gioi_han])
            doan = doan[gioi_han:]
        hien_tai = doan
    if hien_tai:
        cac_phan.append(hien_tai)
    return cac_phan


def gui_ve_telegram(noi_dung_bao_cao: str) -> None:
    """Gửi báo cáo về Telegram, tự động chia nhỏ nếu vượt giới hạn ký tự."""
    nhat_ky.info("Đang đẩy báo cáo về Telegram...")
    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
    for phan in _chia_tin_nhan(noi_dung_bao_cao):
        du_lieu = {"chat_id": config.TELEGRAM_CHAT_ID, "text": phan}
        phan_hoi = requests.post(url, json=du_lieu, timeout=config.HTTP_TIMEOUT)
        if phan_hoi.status_code != 200:
            nhat_ky.error("Telegram trả về lỗi %s: %s", phan_hoi.status_code, phan_hoi.text)
            phan_hoi.raise_for_status()


def gui_email(noi_dung_bao_cao: str) -> None:
    """Gửi báo cáo qua email bằng SMTP (hỗ trợ STARTTLS cổng 587 và SSL cổng 465)."""
    nguoi_nhan = [dc.strip() for dc in config.EMAIL_TO.split(",") if dc.strip()]
    nhat_ky.info("Đang gửi báo cáo qua email tới %s...", ", ".join(nguoi_nhan))

    thu = EmailMessage()
    thu["Subject"] = config.EMAIL_SUBJECT
    thu["From"] = config.EMAIL_FROM
    thu["To"] = ", ".join(nguoi_nhan)
    thu.set_content(noi_dung_bao_cao)

    if config.SMTP_PORT == 465:
        may_chu = smtplib.SMTP_SSL(
            config.SMTP_HOST, config.SMTP_PORT, timeout=config.HTTP_TIMEOUT
        )
    else:
        may_chu = smtplib.SMTP(
            config.SMTP_HOST, config.SMTP_PORT, timeout=config.HTTP_TIMEOUT
        )
    with may_chu:
        if config.SMTP_PORT != 465:
            may_chu.starttls()
        may_chu.login(config.SMTP_USER, config.SMTP_PASSWORD)
        may_chu.send_message(thu, to_addrs=nguoi_nhan)


def cong_viec_hang_ngay(chay_thu: bool = False) -> None:
    """Một lượt hoàn chỉnh: quét → phân tích → gửi tới mọi kênh đã cấu hình."""
    nhat_ky.info("=== KÍCH HOẠT QUY TRÌNH QUÉT TIN TỰ ĐỘNG ===")
    danh_sach_bai = quet_tat_ca_tin()
    if not danh_sach_bai:
        nhat_ky.warning("Không tìm thấy dữ liệu tin tức mới.")
        return

    try:
        bao_cao = claude_loc_va_phan_tich(danh_sach_bai)
    except Exception as loi:  # noqa: BLE001
        nhat_ky.error("Lỗi khi gọi Claude API: %s", loi)
        return

    if chay_thu:
        nhat_ky.info("[CHẠY THỬ] Báo cáo (không gửi đi):\n%s", bao_cao)
        nhat_ky.info("=== QUY TRÌNH HOÀN THÀNH ===")
        return

    da_gui = False
    if config.telegram_da_cau_hinh():
        try:
            gui_ve_telegram(bao_cao)
            da_gui = True
        except Exception as loi:  # noqa: BLE001
            nhat_ky.error("Lỗi khi gửi Telegram: %s", loi)
    if config.email_da_cau_hinh():
        try:
            gui_email(bao_cao)
            da_gui = True
        except Exception as loi:  # noqa: BLE001
            nhat_ky.error("Lỗi khi gửi email: %s", loi)

    if not da_gui:
        nhat_ky.error("Không gửi được báo cáo qua bất kỳ kênh nào.")
    nhat_ky.info("=== QUY TRÌNH HOÀN THÀNH ===")


VAN_BAN_TRO_GIUP = """\
cách dùng: python macro_news_bot.py [-h] [--once] [--dry-run]

Claude AI lọc & phân tích tin vĩ mô → Telegram

tùy chọn:
  -h, --help   hiển thị hướng dẫn này rồi thoát
  --once       chạy một lần rồi thoát
  --dry-run    in báo cáo ra màn hình, không gửi Telegram
"""


def _phan_tich_tham_so() -> argparse.Namespace:
    """Đọc tham số dòng lệnh với văn bản trợ giúp bằng tiếng Việt."""
    bo_phan_tich = argparse.ArgumentParser(add_help=False)
    bo_phan_tich.add_argument("-h", "--help", action="store_true")
    bo_phan_tich.add_argument("--once", action="store_true")
    bo_phan_tich.add_argument("--dry-run", action="store_true")
    tham_so = bo_phan_tich.parse_args()
    if tham_so.help:
        print(VAN_BAN_TRO_GIUP)
        raise SystemExit(0)
    return tham_so


def main() -> int:
    tham_so = _phan_tich_tham_so()

    # Ở chế độ chạy thử chỉ cần khóa Claude; ngược lại cần đủ cả Telegram.
    try:
        if tham_so.dry_run:
            if not config.ANTHROPIC_API_KEY:
                raise RuntimeError("Thiếu ANTHROPIC_API_KEY.")
        else:
            config.kiem_tra()
    except RuntimeError as loi:
        nhat_ky.error("%s", loi)
        return 1

    if tham_so.once or tham_so.dry_run:
        cong_viec_hang_ngay(chay_thu=tham_so.dry_run)
        return 0

    schedule.every().day.at(config.DAILY_RUN_TIME).do(cong_viec_hang_ngay)
    nhat_ky.info(
        "Hệ thống đã bật. Đang chạy ngầm và đợi đến %s hằng ngày...", config.DAILY_RUN_TIME
    )
    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    sys.exit(main())
