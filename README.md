# Aitintuc — Bot phân tích tin vĩ mô bằng Claude AI

Hệ thống tự động **quét tin tức RSS vĩ mô → dùng Claude AI lọc & phân tích → gửi báo cáo tiếng Việt về Telegram và/hoặc Email** hằng ngày.

Bot chỉ chọn ra 3–5 tin quan trọng nhất tác động tới: chiến sự Mỹ–Iran, kinh tế vĩ mô Mỹ, lãi suất Fed, thị trường Forex và sức mạnh đồng USD; sau đó viết báo cáo kèm đánh giá tác động tới USD, Vàng, Dầu thô và các cặp tỷ giá.

## Tính năng

- Thu thập tin từ nhiều nguồn RSS (WSJ, CNBC, MarketWatch… có thể tùy chỉnh).
- Bỏ qua nguồn lỗi thay vì làm hỏng cả quy trình.
- Claude AI lọc tin rác và viết báo cáo vĩ mô có cấu trúc.
- Gửi báo cáo qua **Telegram và/hoặc Email** (cấu hình kênh nào thì gửi kênh đó).
- Tự động chia nhỏ tin nhắn dài (Telegram giới hạn 4096 ký tự).
- Chạy theo lịch hằng ngày hoặc chạy thủ công một lần.
- **Khóa API/bí mật đọc từ biến môi trường**, không hard-code trong mã nguồn.

## Cài đặt

```bash
# 1. Cài thư viện
pip install -r requirements.txt

# 2. Tạo file cấu hình bí mật
cp .env.example .env
# rồi mở .env và điền ANTHROPIC_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
```

### Lấy thông tin cần thiết

| Biến | Cách lấy |
|------|----------|
| `ANTHROPIC_API_KEY` | Tạo tại [console.anthropic.com](https://console.anthropic.com) |
| `TELEGRAM_BOT_TOKEN` | Nhắn `/newbot` cho [@BotFather](https://t.me/BotFather) trên Telegram |
| `TELEGRAM_CHAT_ID` | Nhắn cho bot của bạn, rồi mở `https://api.telegram.org/bot<TOKEN>/getUpdates` để xem `chat.id` |
| `SMTP_PASSWORD` (Gmail) | Bật 2FA rồi tạo **App Password** tại [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) |

> Cần cấu hình **ít nhất một** kênh gửi (Telegram hoặc Email). Có thể bật cả hai cùng lúc.

## Cách chạy

```bash
# Chạy ngầm theo lịch hằng ngày (mặc định 20:30)
python macro_news_bot.py

# Chạy quy trình một lần ngay lập tức rồi thoát
python macro_news_bot.py --once

# In báo cáo ra màn hình để thử, KHÔNG gửi Telegram (chỉ cần ANTHROPIC_API_KEY)
python macro_news_bot.py --dry-run
```

## Cấu hình

Tất cả cấu hình đọc từ biến môi trường (xem `.env.example`):

| Biến | Mặc định | Ý nghĩa |
|------|----------|---------|
| `ANTHROPIC_API_KEY` | *(bắt buộc)* | Khóa API Claude |
| `TELEGRAM_BOT_TOKEN` | *(kênh Telegram)* | Token bot Telegram |
| `TELEGRAM_CHAT_ID` | *(kênh Telegram)* | ID cuộc trò chuyện nhận báo cáo |
| `SMTP_HOST` | *(kênh Email)* | Máy chủ SMTP, vd. `smtp.gmail.com` |
| `SMTP_PORT` | `587` | Cổng SMTP (`587`=STARTTLS, `465`=SSL) |
| `SMTP_USER` | *(kênh Email)* | Tài khoản đăng nhập SMTP |
| `SMTP_PASSWORD` | *(kênh Email)* | Mật khẩu SMTP (Gmail: dùng **App Password**) |
| `EMAIL_FROM` | `=SMTP_USER` | Địa chỉ gửi |
| `EMAIL_TO` | *(kênh Email)* | Người nhận (nhiều người: ngăn cách dấu phẩy) |
| `EMAIL_SUBJECT` | `📢 Báo cáo...` | Tiêu đề email |
| `CLAUDE_MODEL` | `claude-sonnet-5` | Mô hình Claude |
| `CLAUDE_MAX_TOKENS` | `4000` | Giới hạn token đầu ra |
| `CLAUDE_TEMPERATURE` | `0.2` | Độ ngẫu nhiên (thấp = logic, thực tế) |
| `DAILY_RUN_TIME` | `20:30` | Giờ chạy hằng ngày (giờ máy chủ) |
| `MAX_ARTICLES` | `80` | Số bài tối đa gửi cho Claude |
| `HTTP_TIMEOUT` | `20` | Timeout mạng (giây) |
| `RSS_FEEDS` | *(danh sách mặc định)* | Danh sách URL RSS, ngăn cách bởi dấu phẩy |

## Bảo mật

- **Không commit file `.env`** (đã có trong `.gitignore`).
- Nếu lỡ để lộ khóa API, hãy thu hồi và tạo khóa mới ngay.
