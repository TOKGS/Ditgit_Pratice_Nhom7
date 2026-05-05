# Lessons Learned - Dự án TinyML ESP32-S3

> Ghi lại các bài học kinh nghiệm sau mỗi lần sửa lỗi / điều chỉnh

---

## Bài học 1: Tên biến trong file `.h` phải khớp với file `.ino`
**Ngày:** 2026-05-05
**Lỗi:** `model = tflite::GetModel(digit_model_NCKH)` — undeclared identifier
**Nguyên nhân:** File `.h` mới dùng tên biến `model_data` nhưng file `.ino` vẫn gọi tên cũ `digit_model_NCKH`
**Sửa:** Thay `digit_model_NCKH` → `model_data` trong `model_digit_NCKH.ino` dòng 133
**Quy tắc rút ra:** Sau khi cập nhật file `.h` (đặc biệt tên mảng model), luôn kiểm tra ngay tất cả chỗ gọi tên biến đó trong file `.ino`

---

## Bài học 2: Thư viện cũ không tương thích với GCC mới (const member + operator=)
**Ngày:** 2026-05-05
**Lỗi:** `error: assignment of read-only member 'flatbuffers::span<T,Extent>::count_'`
**Nguyên nhân:** `TensorFlowLite_ESP32 v1.0.0` khai báo `count_` và `data_` là `const` nhưng `operator=` cố gán lại. GCC mới (ESP32 core 3.3.7) kiểm tra nghiêm hơn.
**Sửa:** Trong `stl_emulation.h` dòng 463-465: bỏ `const` khỏi `pointer const data_` và `const size_type count_`. Thêm `return *this;` vào `operator=`.
**Quy tắc rút ra:** Khi dùng ESP32 Arduino core >= 3.0, cần patch thủ công các thư viện cũ (pre-2022). Ghi nhớ patch này để tái sử dụng.

---

## Bài học 3: Thư viện đi kèm driver LCD không cần thiết gây lỗi build
**Ngày:** 2026-05-05
**Lỗi:** `error: implicit declaration of function 'gpio_pad_select_gpio'` trong nhiều file LCD driver
**Nguyên nhân:** `TensorFlowLite_ESP32` đi kèm thư mục `src/screen/` chứa driver cho các màn hình LCD (ili9341, ssd1306...) — những driver này dùng API cũ của ESP32 không còn tồn tại trong core 3.x
**Sửa:** Di chuyển toàn bộ thư mục `src/screen/` → `screen_disabled/` (ra ngoài `src/`) để Arduino IDE không scan và biên dịch nữa.
**Quy tắc rút ra:** Chỉ đổi tên trong `src/` là chưa đủ — Arduino IDE vẫn scan sub-folder. Phải chuyển ra **ngoài** thư mục `src/` hoàn toàn.

---

## Bài học 4: `placement new` yêu cầu `operator delete` là public trong GCC mới
**Ngày:** 2026-05-05
**Lỗi:** `error: 'static void tflite::MicroErrorReporter::operator delete(void*)' is private within this context`
**Nguyên nhân:** Macro `TF_LITE_REMOVE_VIRTUAL_DELETE` trong `compatibility.h` khai báo `operator delete` là private (nằm trong section `private:` của class). GCC mới yêu cầu `operator delete` phải **public** khi dùng placement new `new (buffer) Object()`.
**Sửa:** Thêm từ khóa `public:` ngay trước khi gọi macro `TF_LITE_REMOVE_VIRTUAL_DELETE` trong các file header của thư viện (ví dụ: `micro_error_reporter.h`, các file trong `arena_allocator`, `memory_planner`, v.v.). **Lưu ý:** Không bọc macro `public:/private:` trong `compatibility.h` vì nó sẽ phá vỡ layout của class khi được gọi.
**Quy tắc rút ra:** Khi gặp lỗi placement new + private delete, cần kiểm tra class declaration — đây là breaking change của GCC >= 12.

---

## Bài học 5: Lỗi sụt giảm độ chính xác nghiêm trọng do Dynamic Range Quantization
**Ngày:** 2026-05-05
**Lỗi:** Kết quả dự đoán trên ESP32 sai lệch lớn so với Python (ví dụ: Python đoán 3 với 72% nhưng ESP32 đoán 9 với 36%).
**Nguyên nhân:** Khi convert TFLite sử dụng `tf.lite.Optimize.DEFAULT`, model bị lượng tử hóa động (Dynamic Range Quantization). Tuy nhiên, thư viện `TensorFlowLite_ESP32 v1.0.0` (phiên bản cũ) xử lý giải mã lượng tử (de-quantize) cho các phép toán như `Conv2D` hoặc `Dense` không chuẩn xác, làm mất mát dữ liệu nghiêm trọng.
**Sửa:** Nếu model nhỏ (như CNN 11KB này), hoàn toàn **không cần lượng tử hóa**. Xóa bỏ cờ `converter.optimizations = [tf.lite.Optimize.DEFAULT]`, xuất model thuần `Float32` và nạp vào ESP32.
**Quy tắc rút ra:** Khi gặp sai lệch inference lớn giữa PC và vi điều khiển, nguyên nhân hàng đầu luôn là Quantization (lượng tử hóa). Ưu tiên chạy bản Float32 trước để làm baseline, chỉ lượng tử hóa (full INT8) khi thực sự thiếu RAM/Flash.

---

## Pattern tổng quát: Patch thư viện cũ cho ESP32 core 3.x

Khi gặp thư viện Arduino cũ (pre-2022) với ESP32 core 3.x, thường gặp 3 loại lỗi:
1. **const assignment** → bỏ `const` khỏi member variable
2. **implicit function declaration** (gpio, lcd API cũ) → loại bỏ file nguồn không cần thiết
3. **private operator delete + placement new** → thêm `public:` vào macro
