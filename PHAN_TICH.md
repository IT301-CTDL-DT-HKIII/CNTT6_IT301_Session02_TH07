# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt hai sổ | Không cần nhập thêm | In số giao dịch và tổng tiền của Hệ thống và Ngân hàng | Nếu sổ rỗng in 0 giao dịch, tổng 0đ |
| 2. Thêm giao dịch | Chọn sổ 1 hoặc 2 (chuỗi); Mã giao dịch (chuỗi VP + từ 4 chữ số); Số tiền (chuỗi đổi sang số nguyên dương) | Đã thêm <mã> <tiền>. Sổ có <số> giao dịch. | Mã sai dạng: Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên; Mã trùng trong sổ: Lỗi: Mã <MÃ> đã có trong sổ; Số tiền <= 0 hoặc không phải số nguyên: Lỗi: Số tiền phải là số nguyên dương; Chọn sổ sai: Lựa chọn không hợp lệ. |
| 3. Đối soát | Chọn giải pháp 1 hoặc 2 (chuỗi) | In 3 dòng: Chỉ có ở hệ thống, Chỉ có ở ngân hàng, Lệch số tiền (mã xếp tăng dần) | Nhóm rỗng in (không có); một hoặc hai sổ rỗng vẫn đối soát bình thường; không làm đổi hai sổ gốc; chọn giải pháp sai: Lựa chọn không hợp lệ. |
| 4. Đo so sánh hai giải pháp | Không cần nhập thêm (chạy với n = 1.000, 2.000, 4.000) | Bảng n \| giải pháp 1 (ms) \| giải pháp 2 (ms) kèm tỉ lệ so với n trước | Không có |
| 5. Thoát và Menu chính | Lựa chọn menu chính 1-5 (chuỗi) | Chuyển chức năng hoặc chọn 5 in Đã lưu biên bản đối soát. Tạm biệt! rồi thoát | Nhập ngoài 1-5: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. |

## 2. Luồng chương trình

1. Khởi tạo system, bank = make_books() để lấy bản sao hai sổ mẫu (mỗi sổ 5 giao dịch).
2. Chạy vòng lặp while True:
   - Gọi show_menu() để in menu chính.
   - Đọc lựa chọn choice từ người dùng:
     - Nếu chọn 1: gọi summary(system) và summary(bank), in tóm tắt từng sổ.
     - Nếu chọn 2: gọi add_menu(system, bank) để chọn sổ, nhập mã và số tiền, gọi add_tx(...) và bắt ValueError để in thông báo lỗi mà không dừng chương trình.
     - Nếu chọn 3: gọi reconcile_menu(system, bank) để chọn giải pháp 1 hoặc 2, gọi reconcile_v1 hoặc reconcile_v2 rồi in kết quả bằng print_result.
     - Nếu chọn 4: gọi benchmark_menu() để chạy benchmark(SIZES) và in bảng so sánh thời gian.
     - Nếu chọn 5: in Đã lưu biên bản đối soát. Tạm biệt! rồi break thoát vòng lặp.
     - Nếu chọn khác 1 đến 5: in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. và lặp lại.

## 3. Hai giải pháp đối soát

### Giải pháp 1

Ý tưởng: Duyệt từng giao dịch ở sổ hệ thống, tìm tuần tự mã đó trong toàn bộ sao kê ngân hàng để phát hiện giao dịch chỉ có ở hệ thống hoặc lệch số tiền; sau đó duyệt từng giao dịch ở sao kê ngân hàng, tìm tuần tự trong sổ hệ thống để phát hiện giao dịch chỉ có ở ngân hàng. Cuối cùng sắp xếp 3 danh sách kết quả tăng dần theo mã.

Minh họa trên dữ liệu mẫu:
- Hệ thống: [VP1001, 150000], [VP1002, 2300000], [VP1003, 89000], [VP1005, 560000], [VP1006, 1200000]
- Ngân hàng: [VP1006, 1200000], [VP1001, 150000], [VP1003, 98000], [VP1004, 45000], [VP1002, 2300000]
- Duyệt VP1001..VP1006 ở hệ thống tìm trong ngân hàng: thấy VP1003 lệch tiền (89000 != 98000), không thấy VP1005 -> chỉ có ở hệ thống: [VP1005].
- Duyệt VP1006..VP1002 ở ngân hàng tìm trong hệ thống: không thấy VP1004 -> chỉ có ở ngân hàng: [VP1004].

Mã giả:
- Với mỗi giao dịch (ma, tien_sys) trong system:
  - Tìm ma trong bank; nếu không thấy thì thêm ma vào only_system; nếu thấy mà tien_sys != tien_bank thì thêm (ma, tien_sys, tien_bank) vào diff_amount.
- Với mỗi giao dịch (ma, tien_bank) trong bank:
  - Tìm ma trong system; nếu không thấy thì thêm ma vào only_bank.
- Sắp xếp only_system, only_bank, diff_amount tăng dần theo mã và trả về.

### Giải pháp 2

Ý tưởng: Tạo bản sao của hai sổ rồi sắp xếp cả hai bản sao tăng dần theo mã giao dịch (không dùng dict/set, không làm đổi sổ gốc). Sau đó dùng hai chỉ số i, j duyệt song song từ đầu đến cuối hai danh sách đã sắp xếp (kỹ thuật hai con trỏ): so sánh mã tại i và j để phân loại ngay vào chỉ có ở hệ thống, chỉ có ở ngân hàng hoặc lệch tiền mà không cần quét lại.

Minh họa trên dữ liệu mẫu:
- sys_sorted: VP1001(150000), VP1002(2300000), VP1003(89000), VP1005(560000), VP1006(1200000)
- bank_sorted: VP1001(150000), VP1002(2300000), VP1003(98000), VP1004(45000), VP1006(1200000)
- Bước 1-2: VP1001 == VP1001 (khớp tiền), VP1002 == VP1002 (khớp tiền), tăng cả i và j.
- Bước 3: VP1003 == VP1003 nhưng 89000 != 98000 -> thêm vào diff_amount, tăng i, j.
- Bước 4: VP1005 > VP1004 -> VP1004 chỉ có ở ngân hàng, tăng j.
- Bước 5: VP1005 < VP1006 -> VP1005 chỉ có ở hệ thống, tăng i.
- Bước 6: VP1006 == VP1006 (khớp tiền), tăng i, j và kết thúc.

Mã giả:
- Tạo sys_sorted = bản sao của system, bank_sorted = bản sao của bank; sắp xếp tăng dần cả hai.
- Đặt i = 0, j = 0.
- Khi i < len(sys_sorted) và j < len(bank_sorted):
  - Nếu sys_sorted[i][0] < bank_sorted[j][0]: thêm sys_sorted[i][0] vào only_system, tăng i.
  - Ngược lại nếu sys_sorted[i][0] > bank_sorted[j][0]: thêm bank_sorted[j][0] vào only_bank, tăng j.
  - Ngược lại (bằng mã): nếu khác số tiền thì thêm (mã, tiền_sys, tiền_bank) vào diff_amount; tăng cả i và j.
- Phần còn dư ở cuối sys_sorted thêm vào only_system; phần còn dư ở cuối bank_sorted thêm vào only_bank.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n^2), với n = 4.000 mất 330.4 ms | O(n log n), với n = 4.000 mất 2.5 ms |
| Bộ nhớ phụ | O(1) ngoài danh sách kết quả | O(n) để lưu hai bản sao đã sắp xếp |
| Độ dễ đọc | Rất dễ hiểu, hai vòng lặp lồng nhau đơn giản | Trung bình, cần hiểu cách sắp xếp và hai con trỏ |
| Dễ bảo trì | Dễ sửa nhưng khó mở rộng khi dữ liệu lớn | Gọn gàng, dễ mở rộng thêm tiêu chí đối soát |
| Phù hợp ngày sale | Không phù hợp, 100.000 giao dịch sẽ mất hàng trăm giây | Rất phù hợp, xử lý 100.000 giao dịch dưới 2 giây |

Phiên bản Python, máy đo: Python 3.14.6 (64-bit), Windows.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 20.7 | 0.6 |
| 2.000 | 80.6 (x3.9) | 1.2 (x2.1) |
| 4.000 | 330.4 (x4.1) | 2.5 (x2.0) |

Lựa chọn và lý do: Chọn Giải pháp 2 cho ngày sale vì độ phức tạp O(n log n) giúp thời gian chạy tăng gần như tuyến tính khi n tăng (khoảng x2 mỗi lần gấp đôi), xử lý 100.000 giao dịch trong vài trăm ms (đạt giới hạn dưới 2 giây), trong khi Giải pháp 1 tăng bậc hai (khoảng x4 mỗi lần n gấp đôi) sẽ gây treo hoặc quá giờ chốt sổ.
