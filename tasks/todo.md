# TODO - Dự án TinyML Digit Classifier trên ESP32-S3

## Mục tiêu
Triển khai mô hình CNN nhận dạng chữ số viết tay (0-9) lên board ESP32-S3 N16R8
sử dụng TensorFlow Lite Micro (TinyML).

---

## ✅ Đã hoàn thành

- [x] **Train model Python** — CNN2D trên dataset sklearn digits (8x8 pixel)
- [x] **Xuất file `.tflite`** — `CNN2D_digits_HTN.tflite` / `digit_model_NCKH.tflite`
- [x] **Viết script `convert.py`** — Chuyển `.tflite` → C hex array cho ESP32
- [x] **Cập nhật `digit_model_NCKH.h`** — File header chứa mảng `model_data[]`
- [x] **Sửa `model_digit_NCKH.ino`** — Đổi tên tham chiếu từ `digit_model_NCKH` → `model_data`
- [x] **Fix lỗi build #1** — `stl_emulation.h`: bỏ `const` khỏi `data_`/`count_`, thêm `return *this`
- [x] **Fix lỗi build #2** — Di chuyển thư mục `screen/` ra ngoài `src/` (driver LCD không cần thiết)
- [x] **Fix lỗi build #3** — `TF_LITE_REMOVE_VIRTUAL_DELETE`: thêm `public:` trước macro ở 9 file header để sửa lỗi `operator delete` là private với placement new.

---

## 🔄 Đang thực hiện

- [x] **Verify biên dịch thành công** — Đã build xong với bản vá thư viện ESP32 core 3.x
- [x] **Upload lên ESP32-S3** — Nạp thành công model Float32 không lượng tử hóa
- [x] **Kiểm tra Serial Monitor** — Inference chính xác, nhãn 0 đạt 97.37%, thời gian 9ms

---

## 📋 Còn lại (tùy chọn / mở rộng)

- [ ] **Tăng độ chính xác model** — Thêm data augmentation hoặc điều chỉnh kiến trúc CNN
- [ ] **Kết nối Camera OV2640** — Chụp ảnh thực tế thay vì dùng mảng hard-coded
- [ ] **Tiền xử lý ảnh camera** — Resize ảnh về 8x8, grayscale, normalize
- [ ] **Tích hợp màn hình OLED** — Hiển thị kết quả nhận dạng trực tiếp trên board

---

## 📊 Kết quả Review

> *(Cập nhật sau khi hoàn thành upload và test trên board)*

| Chữ số mẫu | Dự đoán | Confidence | Kết quả |
|---|---|---|---|
| 0 | - | - | - |
| 1 | - | - | - |
| 2 | - | - | - |
| 3 | - | - | - |
| 5 | - | - | - |
