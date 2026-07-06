# CLAUDE.md

Hướng dẫn dành cho các trợ lý AI (Claude Code và những công cụ khác) khi làm việc
trong kho mã nguồn này.

## Tình trạng hiện tại

Kho mã nguồn này là một **dự án mới, gần như trống rỗng**. Tại thời điểm viết tài
liệu này, nó chỉ chứa:

- `README.md` — một dòng tiêu đề duy nhất (`# Aitintuc`)
- `CLAUDE.md` — chính là tệp này

**Chưa có mã nguồn, hệ thống build, tệp khai báo phụ thuộc, kiểm thử (test) hay
cấu hình CI nào cả.** Đừng giả định rằng đã tồn tại một ngôn ngữ, framework hay
cấu trúc thư mục nào — chưa có gì được thiết lập. Cái tên "Aitintuc" gợi ý đây có
thể là một dự án tiếng Việt ("AI tin tức"), nhưng không có gì trong kho xác nhận
mục đích, công nghệ hay phạm vi. Hãy xác nhận ý định với người dùng trước khi dựng
khung dự án.

## Quy ước làm việc

### Nhánh Git

- Nhánh mặc định là `main`.
- Công việc của tính năng/trợ lý được thực hiện trên các nhánh riêng
  (ví dụ: `claude/<chủ-đề>`).
- **Không bao giờ push trực tiếp lên `main`** khi chưa được cho phép rõ ràng. Hãy
  phát triển trên một nhánh tính năng, commit với thông điệp rõ ràng, và push lên
  đó.

### Commit

- Viết thông điệp commit rõ ràng, giải thích *lý do* (tại sao), chứ không chỉ *cái gì*.
- Luôn cập nhật tệp `CLAUDE.md` này khi kho mã nguồn phát triển (xem bên dưới).

## Dành cho trợ lý: khởi tạo dự án

Vì hiện chưa có quy ước nào để tuân theo, khi được yêu cầu thêm mã nguồn:

1. **Hỏi trước** nếu chưa rõ ngôn ngữ, framework và mục đích của dự án. Đừng tự ý
   chọn công nghệ.
2. Sau khi đã chọn công nghệ, hãy thiết lập khung dự án tiêu chuẩn cho công nghệ đó
   (tệp khai báo phụ thuộc, `.gitignore`, cấu hình formatter/linter, trình chạy
   test, một quy trình CI tối thiểu) để làm nền tảng cho công việc sau này.
3. **Cập nhật ngay tệp này** để ghi lại cấu trúc thực tế, các lệnh và quy ước ngay
   khi chúng xuất hiện. Hãy thay thế các mục giữ chỗ bên dưới.

## Cấu trúc (sẽ được bổ sung)

_Chưa có cấu trúc dự án nào tồn tại. Hãy ghi lại các thư mục và trách nhiệm của
chúng ở đây sau khi mã nguồn được thêm vào._

## Quy trình phát triển (sẽ được bổ sung)

_Chưa có lệnh build, test, lint hay run nào. Sau khi công cụ được thêm vào, hãy
ghi lại các lệnh chính xác ở đây, ví dụ:_

- Cài đặt phụ thuộc: _Chưa xác định_
- Chạy ứng dụng: _Chưa xác định_
- Chạy kiểm thử: _Chưa xác định_
- Lint / định dạng mã: _Chưa xác định_

## Quy ước quan trọng (sẽ được bổ sung)

_Chưa có quy ước nào ở cấp độ mã nguồn được thiết lập. Hãy ghi lại các quy ước về
đặt tên, định dạng, xử lý lỗi và các mẫu kiến trúc ở đây khi chúng dần hình thành._
