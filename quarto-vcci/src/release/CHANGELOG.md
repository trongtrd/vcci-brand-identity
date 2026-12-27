# Thay đổi

Đánh số theo [SemVer](https://semver.org/lang/vi/): bản vá (1.0.x) sửa lỗi, không đổi bố cục; bản phụ (1.x.0) thêm tùy chọn hoặc định dạng; bản chính (x.0.0) đổi khóa YAML hoặc bố cục.

## 1.1.1 (27/12/2026)

Bản vá cho tờ trình. Bố cục và khóa YAML không đổi so với 1.1.0.

- **Sửa nhãn mức độ khẩn của tờ trình PDF với Quarto 1.10** (khóa `priority`, ví dụ "KHẨN", "URGENT"): khung nhãn bị tụt xuống so với chữ "TỜ TRÌNH". Tờ trình dựng bằng Quarto 1.9, bản Word và ba định dạng còn lại không bị ảnh hưởng.

## 1.1.0 (27/12/2026)

Thêm định dạng thứ tư. Bìa báo cáo đổi họa tiết; nội dung và khóa YAML của ba định dạng cũ không đổi.

- **Bài trình bày `vcci-slides`** (Reveal.js): một file HTML tự mang font, trình chiếu không cần mạng, xuất được PDF có số trang. Có bìa và trang mở đầu phần với trống đồng, thẻ số liệu, biểu đồ kèm nhận xét, biểu đồ dựng dần theo dòng mã, slide kết có mã QR. Tự xếp lại trên điện thoại và máy tính bảng dựng đứng. Mẫu: `slides.qmd`.
- **Theme biểu đồ** có cỡ chữ cho slide: `vcci.use(slides=True)` trong Python; `vcci_setup()` trong R tự nhận ra bài trình bày.
- **Họa tiết trống đồng trên bìa báo cáo** (PDF và Word) nay lấy nguyên đường nét từ trống trong logo VCCI. Họa tiết cũ là hình tự vẽ, có chi tiết không đúng với trống Đông Sơn. Nên dựng lại báo cáo trước khi phát hành hoặc in lại.
- Sửa lỗi họa tiết trên bìa PDF bị cắt ngang ở nửa dưới khối xanh.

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
