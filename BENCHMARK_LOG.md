# Nhật ký Benchmark — Các lần chạy mô hình SEIRV

| Lần chạy | Cấu hình / Thay đổi chính | Kết quả Train (0–44d) | Kết quả Test (45–59d) | Trạng thái & Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| **Lần 1** | Cấu hình ban đầu (`u_max` chưa được ép nhịp tiêm đủ mạnh trên chuỗi kiểm tra) | `R2: 0.9980` (`RMSE: 225.22`) | `RMSE: 50662.81`, `R2: -7.5186` | **Lệch mạnh ở tập kiểm tra:** Khớp tốt 45 ngày đầu nhưng dự báo 15 ngày sau vọt sai số lớn do tốc độ tiêm chưa hãm đà tăng `I(t)`. |
| **Lần 2** | Chạy lại bản cũ khi chưa lưu/ghi đè đủ thay đổi vào `seirv_model.py` | `R2: 0.9980` (`RMSE: 225.22`) | `RMSE: 50662.81`, `R2: -7.5186` | **Chưa đổi kết quả:** Do file chưa lưu hoặc chưa chạy đúng bản cập nhật mới nhất. |
| **Lần 3** | Cập nhật hàm tối ưu toàn cục (`seed=42`) & thêm phân tích độ nhạy OAT (`+-10%`) | `RMSE: 226.36`, `R2: 0.9980` | `RMSE: 2987.32`, `R2: 0.9704` | **Đạt / Ổn định:** `R²` kiểm tra tăng từ `-7.5186` lên `0.9704`; `beta` nhạy nhất (`83.85%`). |
| **Lần 4** | Gắn `forecast_future` nhưng truyền sai trạng thái xuất phát (`y0` đầu thay vì `sim_all[-1]`) | `RMSE: 226.36`, `R2: 0.9980` | `RMSE: 2987.32`, `R2: 0.9704` | **Lệch pha chuỗi dự báo:** Ngày 60 bắt đầu từ giá trị thấp không nối tiếp mượt từ cuối ngày 59. |
| **Lần 5** | Gọi `plot_results` (`plt.show()`) trên môi trường gặp vấn đề backend `tkinter` | — | — | **Lỗi runtime đồ thị:** Dừng ở `tkinter` `mainloop()` khi hiển thị cửa sổ tương tác. |
| **Lần 6** | Sửa `forecast_future` nối từ `sim_all[-1]`, dùng backend `Agg` lưu `results_seirv.png`, dự báo 30 ngày | `RMSE: 226.36`, `R2: 0.9980` | `RMSE: 2987.32`, `R2: 0.9704` | **Hoàn chỉnh:** Lưu `results_seirv.png`; dự báo đỉnh `117,733` ca tại ngày 73, ngày 89 còn `69,699` ca (`V(89) = 253,029`). |