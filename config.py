"""Cấu hình hệ thống — đọc từ biến môi trường (không hard-code khóa API).

Tạo file `.env` (dựa trên `.env.example`) hoặc export biến môi trường trước khi chạy.
"""

import os

try:
    # python-dotenv là tùy chọn: nếu có, tự động nạp file .env
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - dotenv là phụ thuộc tùy chọn
    pass


def _lay_bat_buoc(ten: str) -> str:
    gia_tri = os.environ.get(ten, "").strip()
    if not gia_tri:
        raise RuntimeError(
            f"Thiếu biến môi trường bắt buộc: {ten}. "
            f"Hãy đặt nó trong file .env hoặc export ra môi trường."
        )
    return gia_tri


# --- Khóa/bí mật (BẮT BUỘC) ---
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "").strip()
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

# --- Tham số mô hình Claude ---
# Mặc định dùng mô hình Sonnet mới nhất; có thể ghi đè qua biến môi trường.
CLAUDE_MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5").strip()
CLAUDE_MAX_TOKENS = int(os.environ.get("CLAUDE_MAX_TOKENS", "4000"))
CLAUDE_TEMPERATURE = float(os.environ.get("CLAUDE_TEMPERATURE", "0.2"))

# --- Email (SMTP) — TÙY CHỌN ---
# Nếu khai báo đủ SMTP_HOST + SMTP_USER + SMTP_PASSWORD + EMAIL_TO thì báo cáo
# sẽ được gửi thêm qua email. Với Gmail: dùng "App Password", KHÔNG dùng mật khẩu thường.
SMTP_HOST = os.environ.get("SMTP_HOST", "").strip()
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))  # 587=STARTTLS, 465=SSL
SMTP_USER = os.environ.get("SMTP_USER", "").strip()
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "").strip()
EMAIL_FROM = os.environ.get("EMAIL_FROM", "").strip() or SMTP_USER
EMAIL_TO = os.environ.get("EMAIL_TO", "").strip()  # nhiều người nhận: ngăn cách bởi dấu phẩy
EMAIL_SUBJECT = os.environ.get(
    "EMAIL_SUBJECT", "📢 Báo cáo biến động vĩ mô hằng ngày"
).strip()

# --- Lịch chạy hằng ngày (giờ 24h, giờ địa phương của máy chủ) ---
DAILY_RUN_TIME = os.environ.get("DAILY_RUN_TIME", "20:30").strip()

# --- Giới hạn kỹ thuật ---
# Số bài tối đa gửi cho Claude mỗi lần (tránh vượt cửa sổ ngữ cảnh / chi phí).
MAX_ARTICLES = int(os.environ.get("MAX_ARTICLES", "80"))
# Thời gian chờ tối đa (giây) cho mỗi request mạng.
HTTP_TIMEOUT = int(os.environ.get("HTTP_TIMEOUT", "20"))

# --- Nguồn tin RSS vĩ mô ---
# Có thể ghi đè bằng biến RSS_FEEDS (danh sách URL ngăn cách bởi dấu phẩy).
_NGUON_MAC_DINH = [
    "https://feeds.a.dj.com/rss/RSSWorldNews.xml",
    "https://feeds.a.dj.com/rss/WSJcomUSBusiness.xml",
    "https://www.cnbc.com/id/10001147/device/rss/rss.html",  # CNBC Tài chính
    "https://www.cnbc.com/id/20910258/device/rss/rss.html",  # CNBC Kinh tế
    "https://feeds.marketwatch.com/marketwatch/topstories/",
]


def _tai_nguon_rss() -> list[str]:
    raw = os.environ.get("RSS_FEEDS", "").strip()
    if not raw:
        return _NGUON_MAC_DINH
    return [url.strip() for url in raw.split(",") if url.strip()]


RSS_FEEDS = _tai_nguon_rss()


def telegram_da_cau_hinh() -> bool:
    """Đã khai báo đủ thông tin để gửi Telegram?"""
    return bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID)


def email_da_cau_hinh() -> bool:
    """Đã khai báo đủ thông tin để gửi email?"""
    return bool(SMTP_HOST and SMTP_USER and SMTP_PASSWORD and EMAIL_TO)


def kiem_tra() -> None:
    """Kiểm tra các bí mật bắt buộc đã được cấu hình. Raise nếu thiếu."""
    _lay_bat_buoc("ANTHROPIC_API_KEY")
    # Cần ít nhất một kênh gửi: Telegram hoặc Email.
    if not (telegram_da_cau_hinh() or email_da_cau_hinh()):
        raise RuntimeError(
            "Cần cấu hình ít nhất một kênh gửi báo cáo:\n"
            "  - Telegram: TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID, hoặc\n"
            "  - Email: SMTP_HOST + SMTP_USER + SMTP_PASSWORD + EMAIL_TO"
        )
