MODEL CARD — HỒ SƠ MÔ HÌNH SEIRV 5 NGĂN

Tổng quan mô hình
- Tên mô hình: Mô hình dịch tễ SEIRV 5 ngăn (S, E, I, R, V) kết hợp tối ưu tham số toàn cục, phân tích độ nhạy một tham số (OAT) và dự báo chuỗi thời gian 30 ngày.
- Bộ giải & tối ưu: Giải hệ phương trình vi phân thường (ODE) 5 ngăn bằng phương pháp RK4; tối ưu tham số toàn cục bằng thuật toán differential_evolution với seed = 42.
- Dữ liệu đầu vào: data/sample_epidemic.csv (60 ngày, từ day = 0 đến day = 59), chia 45 ngày đầu (day 0-44) để khớp/huấn luyện và 15 ngày sau (day 45-59) để kiểm tra ngoài mẫu.

Tham số tối ưu đạt được
- beta = 0.4834
- u_max = 0.00623
- k = 0.4088
- t_mid = 18.95
- E0 = 0.2

Hiệu năng đánh giá & Độ nhạy OAT
- Tập huấn luyện (0-44 ngày): RMSE = 226.36, R2 = 0.9980.
- Tập kiểm tra (45-59 ngày): RMSE = 2987.32, R2 = 0.9704.
- Độ nhạy OAT (+-10%): Tham số beta có mức biến thiên nhạy cảm lớn nhất ở mức 83.85%.

Dự báo 30 ngày (ngày 60-89)
- Đỉnh dự báo: 117,733 ca vào ngày 73.
- Cuối chu kỳ dự báo (ngày 89): Số ca còn 69,699 ca và số người tiêm tích lũy đạt V(89) = 253,029.

Visual / Minh họa kết quả
- Tệp biểu đồ chính: results_seirv.png (nằm trong thư mục gốc dự án).
- Nội dung hiển thị trên visual: Đối chiếu chuỗi mô phỏng với dữ liệu thực tế trên giai đoạn huấn luyện (0-44 ngày) và kiểm tra (45-59 ngày), thể hiện mức độ nhạy OAT (nổi bật ở beta = 83.85%) và đường dự báo 30 ngày (ngày 60-89) với đỉnh 117,733 ca ngày 73, ngày 89 còn 69,699 ca và V(89) = 253,029.
- Cách chèn vào báo cáo: Chèn ảnh results_seirv.png căn giữa trang ngay sau phần kết quả/dự báo và kèm chú thích ngắn gọn bên dưới.

Giả định & Hạn chế sử dụng
- Mô hình giả định quần thể đóng, chưa tính tái nhiễm, độ trễ miễn dịch, phân tầng tuổi hay biến động hành vi/chính sách y tế.
- Sai số dự báo tăng dần khi kéo dài khoảng thời gian dự báo xa khỏi tập dữ liệu quan sát.