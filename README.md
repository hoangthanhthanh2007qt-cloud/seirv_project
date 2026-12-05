# Mô hình SEIRV 5 Ngăn — Tối ưu tham số, Độ nhạy OAT và Dự báo 30 ngày

Kho mã này phục vụ phần triển khai kỹ thuật cho báo cáo môn Phương pháp nghiên cứu. Chi tiết bối cảnh, nhận định chuyên môn và hạn chế được trình bày trong báo cáo chính, tham chiếu tới các tệp trong repo này.

## Cấu trúc thư mục
- `seirv_model.py`: Mô hình ODE 5 ngăn (`S, E, I, R, V`), bộ giải `RK4`, tối ưu toàn cục `differential_evolution` (cố định `seed=42`), đánh giá `RMSE` và `R²` trên tập khớp (0–44 ngày) và tập kiểm tra (45–59 ngày), phân tích độ nhạy một tham số (`OAT`), xuất ảnh `results_seirv.png` và dự báo 30 ngày (ngày 60–89).
- `data/sample_epidemic.csv`: Dữ liệu chuỗi thời gian đầu vào (`day`, `active_infected`, `cum_vaccinated`).
- `MODEL_CARD.md`: Hồ sơ mô hình (1 trang).
- `DATA_CARD.md`: Hồ sơ dữ liệu (1 trang).
- `BENCHMARK_LOG.md`: Nhật ký đầy đủ các lần chạy thử nghiệm (kể cả lần lệch kiểm tra và lỗi backend đồ thị).
- `DEMO_VIDEO_SCRIPT.md`: Kịch bản quay video demo 3 phút.

## Cách tái lập kết quả (Seed = 42)
1. Cài thư viện:
   ```powershell
   python -m pip install -r requirements.txt