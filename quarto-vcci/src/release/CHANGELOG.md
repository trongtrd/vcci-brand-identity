# Thay đổi

Đánh số theo [SemVer](https://semver.org/lang/vi/): bản vá (1.0.x) sửa lỗi, không đổi bố cục; bản phụ (1.x.0) thêm tùy chọn hoặc định dạng; bản chính (x.0.0) đổi khóa YAML hoặc bố cục.

## 1.0.1 (26/12/2026)

Bản vá lỗi và tài liệu. Bố cục và khóa YAML không đổi so với 1.0.0.

- **Sửa lỗi không xuất được PDF với Quarto 1.10** (`path must not contain a backslash`): báo cáo và tờ trình dừng ở bước Typst.
- README viết lại cho mọi người dùng: cài đặt từng bước, cách viết nội dung, bảng khóa YAML, lỗi thường gặp.
- Ghi rõ đây không phải bộ mẫu chính thức của VCCI; sửa lại phần quyền sử dụng logo trong `LICENSE.md`.
- Thêm `CITATION.cff` để trích dẫn bộ mẫu.
- Repo đổi tên từ `quarto-vcci` thành `vcci-quarto`; lệnh dùng tên cũ vẫn chạy.

## 1.0.0 (10/10/2026)

Bản phát hành đầu tiên.

- Ba định dạng, mỗi định dạng có PDF (Typst) và Word:
  - `vcci-report`: báo cáo tư vấn có bìa, trang thông tin, mục lục và bìa sau;
  - `vcci-wp`: working paper có số hiệu, tóm tắt song ngữ, mã JEL, APA;
  - `vcci-memo`: tờ trình.
- Báo cáo và tờ trình trích dẫn kiểu Chicago chú thích cuối trang; working paper dùng APA.
- Khối `lead`, `figures`, `highlight`, `label`; hộp `callout` theo màu trạng thái VCCI; dấu "Bản thảo"/"Mật".
- Font Lora, Be Vietnam Pro, JetBrains Mono đi kèm; tô cú pháp theo màu VCCI.
- Theme biểu đồ cho matplotlib, ggplot2 và Stata.
- Tiếng Việt mặc định; `lang: en` cho tài liệu tiếng Anh.
