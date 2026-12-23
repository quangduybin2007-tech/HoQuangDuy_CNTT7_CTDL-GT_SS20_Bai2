# Phân tích và thiết kế: hợp nhất đơn flash sale Shopee

> Mã nguồn và tài liệu tham khảo có hỗ trợ AI. Đề quy định AI-0, vì vậy sinh viên cần tự triển khai, tự phân tích và kiểm tra khi làm bài chính thức. Số đo ghi dưới đây được chạy thực tế trong môi trường kiểm thử.

## 1. Input / Output

Mỗi đơn là tuple (thời điểm, mã đơn, số lượng): thời điểm và mã là str, số lượng là int dương. Hai máy chủ giữ list đơn theo thời điểm tăng không giảm. Khi trùng thời điểm, tất cả đơn của A đứng trước B; các đơn trong cùng máy chủ giữ thứ tự ban đầu. Thời điểm HH:MM:SS có độ rộng cố định nên so sánh chuỗi tương ứng thứ tự thời gian trong phạm vi dữ liệu.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem đơn của hai máy chủ | Hai list đơn hiện tại | Máy chủ A:, danh sách A; Máy chủ B:, danh sách B | Máy chủ rỗng chỉ có tiêu đề, không có dòng đơn. Không thay đổi dữ liệu. |
| 2. Chọn giải pháp | Chuỗi "1" hoặc "2" | Đang dùng giải pháp 1 (hoặc 2) | Lỗi: Giải pháp phải là 1 hoặc 2. Giữ lựa chọn trước đó nếu nhập sai. |
| 3. Xem danh sách hợp nhất | Hai list và giải pháp đang chọn | Các đơn theo thời gian; Giải pháp 2: 8 đơn, 7 phép so sánh | Trùng thời điểm ưu tiên A; cả hai rỗng cho 0 đơn, 0 phép so sánh; không sửa hai list. |
| 4. Phân bổ hàng | Chuỗi số hàng trong kho | Các dòng SP10001 nhận 2 sp, ...; Giao cho 4 đơn | Lỗi: Số hàng phải là số nguyên từ 1 đến 100000. Nếu không đủ cho đơn cuối, giao phần còn lại; các đơn sau bị bỏ qua. |
| 5. Đo | Các cỡ n = 2000, 4000, 8000 | Bảng thời gian ms và số phép so sánh của mỗi cách | Dùng dữ liệu sinh riêng, không thay đổi đơn gốc và lựa chọn hiện tại. |
| 6. Thoát | Lựa chọn "6" | Tạm biệt! | Kết thúc vòng lặp. |
| Menu chính sai | Chuỗi ngoài "1"–"6" | — | Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6. |

### Giao diện nghiệp vụ

| Hàm | Đầu vào | Trả về / tác động |
|---|---|---|
| make_servers() | Không có | Tuple hai list đơn mẫu, giữ nguyên hàm có sẵn. |
| merge_v1(server_a, server_b) | Hai list tuple | Tuple (list mới hợp nhất, int số phép so sánh) bằng Merge sort tự viết. |
| merge_v2(server_a, server_b) | Hai list đã xếp | Cùng thứ tự kết quả như v1, số so sánh riêng; trộn một lần. |
| choose(which) | str lựa chọn | Hàm merge_v1 hoặc merge_v2; bỏ khoảng trắng hai đầu; nếu sai ném ValueError đúng thông báo. |
| allocate(merged, stock_text) | List đơn đã hợp nhất; str lượng kho | List (mã đơn, số nhận) cho các đơn được giao ít nhất một sản phẩm. Không sửa list. Kho sai ném ValueError. |
| benchmark(sizes=(2000,4000,8000)) | Iterable kích thước int | List các tuple (n, ms1, ms2, c1, c2), đo trên cùng dữ liệu. |
| make_fake_server(rng, count, prefix) | Random, count: int, prefix: str | List đơn giả đã xếp theo thời điểm; giữ nguyên hàm có sẵn. |

Cách nhập kho: chấp nhận chuỗi chữ số ASCII, bỏ khoảng trắng hai đầu, rồi kiểm tra phạm vi 1 đến 100000. Chương trình chỉ mô phỏng mỗi lần phân bổ từ lượng nhập vào; không trừ kho hoặc xóa đơn lâu dài vì đề không yêu cầu trạng thái kho.

## 2. Luồng chương trình

```text
server_a, server_b = make_servers()
which = "2"
merge = choose(which)
Lặp:
    In menu chính, nhập choice
    Nếu "1": show_orders(A) và show_orders(B)
    Nếu "2":
        In menu phụ, nhập candidate
        merge = choose(candidate)
        which = candidate
        In giải pháp đang dùng
    Nếu "3":
        rows, comparisons = merge(A, B)
        In rows và tổng số đơn, số so sánh
    Nếu "4":
        Nhập stock_text
        rows, _ = merge(A, B)
        allocations = allocate(rows, stock_text)
        In từng mã và số lượng nhận
        In tổng số đơn nhận hàng
    Nếu "5":
        In kết quả benchmark
    Nếu "6": in lời chào và kết thúc
    Nếu lựa chọn sai: in thông báo menu sai
    Nếu ValueError: in "Lỗi: " + thông báo rồi quay lại menu
```

Chương trình dùng hàm đang chọn cho cả xem danh sách và phân bổ hàng. Hàm choose kiểm tra lựa chọn trước khi trả về hàm hợp nhất; nếu lỗi thì các biến merge và which không bị gán lại. Hàm nghiệp vụ không gọi input() hay print().

## 3. Hai giải pháp: ý tưởng, hình, mã giả

### Dữ liệu 8 đơn mẫu

Để minh họa gọn, chỉ ghi giây trong khung 10:00 và mã đơn.

```text
A: [01 SP10001] [03 SP10004] [03 SP10005] [07 SP10008]
B: [02 SP10002] [03 SP10003] [05 SP10006] [06 SP10007]
```

### Giải pháp 1: nối A trước B, rồi Merge sort ổn định

Nối hai list theo đúng A rồi B thành bản sao mới. Chia đệ quy danh sách nối đến các đoạn 0 hoặc 1 phần tử; trộn hai nửa đã xếp bằng thời điểm. Lấy nửa trái trước nếu bằng thời điểm để bảo đảm ổn định. Cộng tất cả số lần so sánh của từng lần trộn.

```text
Nối: [01 10001, 03 10004, 03 10005, 07 10008,
      02 10002, 03 10003, 05 10006, 06 10007]
                             |
                +------------+------------+
                |                         |
        [01,03,03,07]                [02,03,05,06]
          /       \                    /       \
      [01,03]    [03,07]            [02,03]    [05,06]
      /   \      /   \              /   \      /   \
    [01] [03]  [03] [07]          [02] [03]  [05] [06]

Trộn từng nửa, rồi trộn ở gốc:
[01 10001, 02 10002, 03 10004, 03 10005,
 03 10003, 05 10006, 06 10007, 07 10008]
```

Mã giả:

```text
merge_v1(A, B):
    items = danh sách mới từ A nối B
    Trả sort_count(items)

sort_count(items):
    Nếu len(items) <= 1:
        Trả list mới cùng 0 phép so sánh
    mid = len(items)//2
    left, cL = sort_count(items[:mid])
    right, cR = sort_count(items[mid:])
    merged, c = merge_count(left, right)
    Trả merged, cL+cR+c
```

### Giải pháp 2: chỉ trộn hai list đã xếp

A và B đã được xếp từ đầu nên có thể gọi thẳng bước merge_count. Dùng hai con trỏ i và j, chỉ lấy đơn kế tiếp từ một trong hai đầu chưa lấy, không chia đệ quy, không chạy lại Merge sort.

Mã giả của bước trộn dùng chung:

```text
merge_count(A, B):
    out = [], i = 0, j = 0, c = 0
    Trong khi i < len(A) và j < len(B):
        c = c + 1
        Nếu thời điểm A[i] <= thời điểm B[j]:
            append A[i] vào out
            i = i + 1
        Ngược lại:
            append B[j] vào out
            j = j + 1
    Nối phần còn lại của A và B vào out
    Trả out, c

merge_v2(A, B):
    Trả merge_count(A, B)
```

Bước trộn chỉ đọc hai list và tạo out mới; nếu một máy chủ rỗng, vẫn tạo bản sao mới của máy chủ còn lại và có 0 phép so sánh.

### Chạy tay lần trộn cuối, cũng là toàn bộ v2

i, j trong bảng là chỉ số **sau** khi lấy đơn. A có 4 đơn, B có 4 đơn.

| Lượt | So thời điểm A và B | Đơn lấy | i | j | Lũy kế so sánh |
|---:|---|---|---:|---:|---:|
| 0 | — | — | 0 | 0 | 0 |
| 1 | 01 <= 02 | A: SP10001 | 1 | 0 | 1 |
| 2 | 03 > 02 | B: SP10002 | 1 | 1 | 2 |
| 3 | 03 <= 03 (ưu tiên A) | A: SP10004 | 2 | 1 | 3 |
| 4 | 03 <= 03 (ưu tiên A) | A: SP10005 | 3 | 1 | 4 |
| 5 | 07 > 03 | B: SP10003 | 3 | 2 | 5 |
| 6 | 07 > 05 | B: SP10006 | 3 | 3 | 6 |
| 7 | 07 > 06 | B: SP10007 | 3 | 4 | 7 |
| 8 | B hết, nối phần dư A | A: SP10008 | 4 | 4 | 7 |

Cả hai giải pháp trả đúng cùng list 8 đơn theo thứ tự ở trên.

### Phân bổ hàng

Duyệt list hợp nhất. Với mỗi đơn, số nhận = min(số lượng đơn, hàng còn). Trừ số nhận khỏi lượng còn; dừng khi bằng 0. Chỉ đưa vào kết quả đơn thực sự nhận hàng.

Ví dụ kho có 6 sản phẩm:

| Đơn | Yêu cầu | Nhận | Kho còn |
|---|---:|---:|---:|
| SP10001 | 2 | 2 | 4 |
| SP10002 | 1 | 1 | 3 |
| SP10004 | 1 | 1 | 2 |
| SP10005 | 3 | 2 | 0 |

Kết quả Giao cho 4 đơn. SP10005 chỉ nhận 2/3 sản phẩm, các đơn sau không nhận gì và không xuất hiện trong list phân bổ.

## 4. Số phép so sánh; tính ổn định của giải pháp 1

### Dữ liệu mẫu

Mỗi lần so hai thời điểm tính một phép. Không đếm so chỉ số hoặc nối phần đuôi list.

Trong v1, cây chia có hai nửa gốc chính là A và B:

| Lần trộn trong v1 | Số phép so sánh |
|---|---:|
| Hai cặp 1+1 của A | 1 + 1 |
| Trộn 2+2 của A (nửa trái hết trước) | 2 |
| Hai cặp 1+1 của B | 1 + 1 |
| Trộn 2+2 của B (nửa trái hết trước) | 2 |
| Trộn 4+4 tại gốc | 7 |
| Tổng | 15 |

V2 chỉ thực hiện lần trộn ở gốc, tổng 7 phép. V1 làm thêm 8 phép so sánh trong các phần vốn đã xếp.

### Theo số đơn n

Gọi nA và nB là độ dài hai máy chủ; n = nA+nB.

- V1: C(n) = C(floor(n/2)) + C(ceil(n/2)) + c_trộn. Một lần trộn n phần tử cần nhiều nhất n-1 phép. Trường hợp xấu nhất, với n >= 1, C(n) = n ceil(log2 n) - 2^ceil(log2 n) + 1, tức O(n log n). Ngay cả khi toàn bộ dữ liệu đã xếp, v1 vẫn chia và trộn nhiều tầng và có Θ(n log n) phép xử lý.
- V2: nếu cả hai list không rỗng, số phép so sánh nằm từ min(nA,nB) đến n-1. Nếu một máy chủ rỗng thì bằng 0. Nếu các đơn xen kẽ đến cuối, số so sánh đạt n-1. Thời gian O(n) vì mỗi phần tử được đưa vào list mới đúng một lần.

Với 8 đơn, cận trên v1 là 17 phép; dữ liệu mẫu thực tế cần 15, không nhất thiết đạt cận trên.

### Vì sao ưu tiên đơn máy chủ A khi trùng thời điểm?

V1 nối toàn bộ A trước B; do đó, trong list ban đầu mọi đơn A đã đứng trước mọi đơn B. Hàm trộn dùng điều kiện thời điểm bên trái <= thời điểm bên phải, nghĩa là khi bằng thời điểm luôn lấy bên trái. Merge sort giữ thứ tự các đơn có khóa bằng nhau; những đơn A vẫn đứng trước B, và các đơn của cùng máy chủ cũng giữ thứ tự ban đầu.

Không được so toàn bộ tuple (thời điểm, mã, số lượng), vì khi trùng thời điểm mã đơn có thể đảo ưu tiên. Ví dụ SP10003 của B có mã nhỏ hơn SP10004 của A, nhưng phải đi sau hai đơn A tại 10:00:03.

## 5. So sánh 5 tiêu chí và số đo

### Phương pháp đo

Mỗi cỡ n sử dụng random.Random(18), hai máy chủ có n//2 và n - n//2 đơn, dùng make_fake_server có sẵn. Sinh hai list trước khi bấm giờ, gọi cả hai giải pháp trên cùng dữ liệu. Số phép so sánh lấy từ kết quả hàm, thời gian đo một lần riêng bằng timeit.timeit(..., number=1), quy đổi sang ms; không tính sinh dữ liệu hoặc in màn hình.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) | So sánh 1 | So sánh 2 |
|---:|---:|---:|---:|---:|
| 2.000 | 2,258 | 0,229 | 11.795 | 1.931 |
| 4.000 | 5,602 | 0,637 | 25.699 | 3.971 |
| 8.000 | 10,608 | 1,241 | 55.451 | 7.995 |

Python 3.12.16; Linux x86_64; CPU Intel Xeon Platinum 8573C. Thời gian thực tế có thể thay đổi theo máy và tải hệ thống.

Với 200.000 đơn (100.000 mỗi máy chủ), seed 8, V2 mất 0,048084 giây và 199.294 phép so sánh. Kết quả có đủ 200.000 đơn và đúng thứ tự, đáp ứng giới hạn 2 giây.

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n log n), nhiều lần trộn, 10,608 ms với 8.000 đơn | O(n), một lần trộn, 1,241 ms với 8.000 đơn |
| Bộ nhớ | O(n) cực đại cho bản nối, lát cắt và kết quả trộn; ngăn xếp O(log n) | O(n) list kết quả và các lát cắt phần dư; chỉ một vòng trộn, không có đệ quy |
| Dễ đọc | Phải hiểu cây chia đệ quy và cộng số phép so sánh | Hai con trỏ i, j, một vòng lặp; dễ đọc hơn |
| Dễ bảo trì | Có thể xếp dữ liệu chưa có thứ tự; nhiều trạng thái đệ quy | Dùng chung hàm trộn, ít thao tác; cần đảm bảo tiền điều kiện hai list đã xếp |
| Phù hợp bối cảnh | Tốn công xếp lại hai list vốn đã xếp | Tận dụng trực tiếp thứ tự có sẵn, phù hợp flash sale nhiều đơn |

V2 nếu không tính list kết quả thì vòng lặp chỉ dùng O(1) biến; bản này dùng lát cắt cho phần đuôi nên có thể cấp phát O(n) ô tạm trong trường hợp xấu nhất. Có thể thay lát cắt bằng vòng lặp append phần dư để tránh cấp phát đó. Với V1, tổng lượng cấp phát qua mọi tầng có thể O(n log n), nhưng bộ nhớ dùng đồng thời O(n).

## 6. Lựa chọn

Chọn V2 làm giải pháp mặc định vì hai máy chủ đảm bảo dữ liệu đã xếp. V2 vừa giữ đúng ưu tiên A khi trùng giờ, vừa giảm số phép so sánh và thời gian. Tại 8.000 đơn, v2 thực hiện 7.995 thay vì 55.451 phép so sánh, và thời gian đo thấp hơn khoảng 8,5 lần.

V1 vẫn có ích nếu một hay cả hai máy chủ gửi dữ liệu chưa xếp; bước trộn trực tiếp của V2 chỉ đúng khi hai đầu vào đã xếp. Khi đó có thể dùng Merge sort ổn định để xếp toàn bộ, hoặc xếp riêng các list trước khi trộn.

### Kiểm chứng

| Đầu vào / thao tác | Mong đợi | Kết quả thực tế |
|---|---|---|
| make_servers(), gọi cả hai giải pháp | Cùng thứ tự 8 đơn; 15 và 7 so sánh | Khớp |
| Các đơn cùng 10:00:03 | SP10004, SP10005 trước SP10003 | Khớp |
| Một máy chủ rỗng | List mới; V2 có 0 so sánh | Khớp |
| Hai máy chủ rỗng | ([], 0) | Khớp |
| 200 cặp list ngẫu nhiên | Hai giải pháp cùng kết quả | Khớp |
| allocate với kho " 6 " | 4 đơn nhận lần lượt 2, 1, 1, 2 sản phẩm | Khớp |
| allocate với kho "100" | Cả 8 đơn nhận đủ | Khớp |
| Kho 0, 100001, 2.5, x, rỗng | ValueError đúng thông báo | Khớp |
| Đổi giải pháp sau lựa chọn sai | Báo lỗi, giữ cách cũ cho đến khi chọn hợp lệ | Khớp |
| V2 với 200.000 đơn | Dưới 2 giây, list đúng thứ tự | 0,048084 giây |
| CLI theo bộ phím chính thức | Đúng các thông báo và không dừng vì lỗi nhập | Khớp |

Kết quả python kiem_tra.py: 5/5 mục đạt.

Nguồn tệp khởi đầu và bộ kiểm tra: https://github.com/cuongtm191221/it301-bai-tap-ve-nha/tree/main/session-18-thuc-hanh-cli/bai-07
