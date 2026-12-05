# Data Card — Dữ liệu đầu vào (`data/sample_epidemic.csv`)

## Nguồn gốc & Phạm vi dữ liệu
- **Tệp dữ liệu:** `data/sample_epidemic.csv` (60 mốc thời gian từ `day = 0` đến `day = 59`).
- **Phân chia huấn luyện / kiểm tra:**
  - Tập khớp / huấn luyện: `day` 0 đến 44 (45 ngày).
  - Tập kiểm tra ngoài mẫu: `day` 45 đến 59 (15 ngày).

## Cấu trúc các trường dữ liệu
- `day`: Chỉ số ngày mô phỏng/quan sát (số nguyên liên tiếp từ `0` đến `59`).
- `active_infected`: Số ca nhiễm hoạt động quan sát theo ngày (dùng làm chuỗi mục tiêu khớp `I(t)` và tính `RMSE`, `R²`).
- `cum_vaccinated`: Số người tiêm vắc-xin tích lũy theo ngày (dùng làm chuỗi mục tiêu khớp đồng thời `V(t)`).

## Tiền xử lý & Giả định đi kèm
- Chuyển đổi các cột số sang `numpy.ndarray` kiểu `float`.
- Chuẩn hóa sai số từng chuỗi theo giá trị lớn nhất trên tập huấn luyện (`scale_I`, `scale_V`) để cân bằng thang đo khi tối ưu đồng thời hai biến.
- Tổng dân số nền đặt cố định `N = 1_000_000.0` và trạng thái ban đầu `S0` được tính bảo toàn tổng dân số từ `I0`, `V0`, `E0`.

## Hạn chế dữ liệu
- Bộ dữ liệu mẫu có độ dài ngắn (60 ngày) và không kèm thông tin phân tầng tuổi, vùng địa lý, số xét nghiệm, độ trễ báo cáo hay biến động hành vi/chính sách nên không đại diện cho mọi bối cảnh dịch thực tế.