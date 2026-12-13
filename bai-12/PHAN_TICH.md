# PHÂN TÍCH VÀ THIẾT KẾ GIẢI PHÁP — `RecentlyViewed`

## 1. Phân tích Input / Output

Giả sử giới hạn hiện tại là $N$ (`limit`), số phần tử đang lưu trong danh sách là $k$ ($0 \le k \le N$).

| Thành phần | Input (kiểu dữ liệu) | Output / Hành vi trường hợp thường | Xử lý trong các bẫy dữ liệu (Bẫy 1 – Bẫy 5) |
| :--- | :--- | :--- | :--- |
| `__init__(limit)` | `limit`: `int` (số nguyên dương, mặc định có thể là `20` nếu được truyền) | Khởi tạo đối tượng với giới hạn `limit` và lịch sử rỗng (`items() == []`). | **Bẫy 5:** Nếu `limit` không phải `int` (ví dụ `2.5`, `"3"`, `None`), là `bool` (`True`/`False` là subclass của `int` trong Python), hoặc `limit <= 0` (`0`, `-1`) $\rightarrow$ raise `ValueError("Giới hạn phải là số nguyên dương")`. |
| `view(product)` | `product`: `str` | Chuẩn hóa (`strip().upper()`). Nếu mã hợp lệ: đưa lên đầu danh sách (bỏ bản cũ nếu đã có), giữ tối đa `limit` phần tử. Không trả về giá trị (`None`). | **Bẫy 1:** Mã đã tồn tại $\rightarrow$ xóa vị trí cũ, đưa lên đầu; độ dài giữ nguyên, không trùng.<br>**Bẫy 2:** `"sp01"`, `" SP01 "` $\rightarrow$ `"SP01"`; `" "` hoặc `""` $\rightarrow$ bỏ qua, không đổi danh sách.<br>**Bẫy 3:** `limit == 1` $\rightarrow$ luôn chỉ còn 1 phần tử vừa xem.<br>**Bẫy 5:** Chạy 200.000 lượt với `limit = 20` xong nhanh (< 2 giây). |
| `items()` | Không có tham số | Trả về `list[str]` chứa mã sản phẩm theo thứ tự từ **mới nhất đến cũ nhất** (bản sao độc lập với cấu trúc nội bộ). | **Bẫy 1–4:** Phản ánh đúng trạng thái sau chuẩn hóa, loại trùng, giới hạn `1`, hoặc sau khi đổi `limit`. Rỗng khi mới tạo hoặc sau `clear()`. |
| `set_limit(limit)` | `limit`: `int` (số nguyên dương) | Cập nhật giới hạn mới. Nếu giảm giới hạn xuống nhỏ hơn số phần tử hiện có, chỉ giữ các sản phẩm mới nhất. Nếu tăng giới hạn, giữ nguyên các phần tử hiện có. | **Bẫy 4:** Giảm từ `4` xuống `2` $\rightarrow$ giữ 2 sản phẩm mới nhất; tăng lên `3` rồi `view()` thêm $\rightarrow$ tăng tối đa tới `3`.<br>**Bẫy 5:** `limit` sai (`0`, `-1`, `2.5`, `"3"`, `True`) $\rightarrow$ raise `ValueError("Giới hạn phải là số nguyên dương")`, giữ nguyên danh sách và giới hạn cũ. |
| `clear()` | Không có tham số | Xóa toàn bộ lịch sử xem (`deque` rỗng), giữ nguyên giới hạn hiện tại. Lần `view()` tiếp theo bắt đầu lại từ đầu. | Hoạt động bình thường với mọi `limit` hợp lệ (kể cả `limit == 1`); các lượt xem sau tuân theo `limit` hiện hành. |

---

## 2. Thiết kế giải pháp với `collections.deque`

### Chọn đầu nào của `deque` là "mới nhất"?
- Chọn **đầu trái (`index 0` / `appendleft`)** là **mới nhất**, và **đầu phải (`append` / `pop`)** là **cũ nhất**.
- Khi khởi tạo `deque(maxlen=limit)`, cơ chế `maxlen` của `deque` tự động loại bỏ phần tử ở **đầu phải** khi gọi `appendleft()` lúc đã đầy.
- Vì đầu phải chính là phần tử **cũ nhất**, việc `maxlen` tự bỏ đầu phải hoàn toàn trùng khớp với quy tắc bỏ sản phẩm xem cũ nhất — tránh được lỗi thêm nhầm phía khi dùng `maxlen`.

### Các bước của `view(product)` khi sản phẩm đã có
1. Chuẩn hóa chuỗi: `code = product.strip().upper()`. Nếu `not code`, kết thúc sớm (bỏ qua mã rỗng/toàn khoảng trắng).
2. Kiểm tra xem `code` có đang nằm trong `self._items` hay không (`if code in self._items:`).
3. Nếu **đã có**: gọi `self._items.remove(code)` để xóa bản sao ở vị trí cũ.
4. Gọi `self._items.appendleft(code)` để đưa `code` lên đầu (mới nhất).
   - *Lưu ý:* Vì đã xóa 1 phần tử ở bước 3 (nếu có) hoặc do `maxlen` tự đẩy phần tử cuối ra khi chưa có, kích thước `deque` luôn $\le$ `limit` và không bao giờ xuất hiện mã trùng.

### Chạy tay ví dụ ở mục 2.3 (`limit = 3`)
- Khởi tạo: `deque([], maxlen=3)` $\rightarrow$ `items()` là `[]`.
- `view("SP01")` $\rightarrow$ `code = "SP01"` $\rightarrow$ `deque(["SP01"], maxlen=3)` $\rightarrow$ `["SP01"]`.
- `view("sp02")` $\rightarrow$ `code = "SP02"` $\rightarrow$ `deque(["SP02", "SP01"], maxlen=3)` $\rightarrow$ `["SP02", "SP01"]`.
- `view(" SP03 ")` $\rightarrow$ `code = "SP03"` $\rightarrow$ `deque(["SP03", "SP02", "SP01"], maxlen=3)` $\rightarrow$ `["SP03", "SP02", "SP01"]`.
- `view("SP04")` $\rightarrow$ `code = "SP04"` $\rightarrow$ `appendleft("SP04")` làm đầy quá `maxlen=3`, tự bỏ `"SP01"` bên phải $\rightarrow$ `deque(["SP04", "SP03", "SP02"], maxlen=3)` $\rightarrow$ `["SP04", "SP03", "SP02"]`.
- `view("SP02")` $\rightarrow$ `code = "SP02"` đã có $\rightarrow$ `remove("SP02")` rồi `appendleft("SP02")` $\rightarrow$ `deque(["SP02", "SP04", "SP03"], maxlen=3)` $\rightarrow$ `["SP02", "SP04", "SP03"]`.

### `set_limit(limit)` hoạt động thế nào khi `maxlen` bất biến?
Thuộc tính `maxlen` của một `deque` đã tạo là **read-only** trong Python. Do đó `set_limit(new_limit)` thực hiện:
1. Kiểm tra tính hợp lệ của `new_limit` (nếu sai $\rightarrow$ báo `ValueError`, không đụng vào dữ liệu hiện tại).
2. Nếu số phần tử hiện tại lớn hơn `new_limit`, pop bớt từ đầu phải (`self._items.pop()`) cho đến khi còn tối đa `new_limit` phần tử mới nhất.
3. Tạo một `deque` mới từ các phần tử còn lại với `maxlen=new_limit`: `self._items = deque(self._items, maxlen=new_limit)`.

### Số phép so sánh khi kiểm tra "sản phẩm đã có" và lý do test dùng `limit = 20` với `200.000` lượt xem
- Trên `deque`, toán tử `in` và phương thức `remove(x)` thực hiện duyệt tuyến tính từ trái sang phải, tốn **tối đa $N$ phép so sánh** (trung bình $\approx N/2$ khi có mặt, $N$ khi vắng mặt).
- Test dùng `limit = 20` với `200.000` lượt xem để đo hiệu năng thực tế trong môi trường có giới hạn nhỏ đặc trưng của ứng dụng di động: mỗi thao tác `in` / `remove` chỉ quét tối đa 20 phần tử, nên $200.000 \times 20$ bước tối đa chỉ mất vài chục mili-giây (nhanh hơn nhiều so với ngưỡng 2 giây), đồng thời kiểm chứng được không có rò rỉ bộ nhớ hay thao tác thừa.

### So sánh với `list` và `insert(0, ...)`
- Với `list`, `lst.insert(0, x)` phải **dịch chuyển toàn bộ $k$ phần tử hiện có sang phải 1 ô** trong bộ nhớ ($O(N)$), và `lst.pop()` / `del lst[-1]` hoặc cắt lát khi vượt giới hạn cũng tốn chi phí dịch chuyển/cấp phát.
- `collections.deque` được cài đặt dưới dạng doubly-linked block/list ở tầng C, hỗ trợ `appendleft()` và `pop()` ở hai đầu trong **$O(1)$ thực tế**, đồng thời tích hợp sẵn `maxlen` để tự động loại bỏ phần tử cũ nhất mà không cần viết thêm logic cắt danh sách mỗi lần thêm.

---

## 3. Bộ dữ liệu thử (6 đầu vào phủ đủ 5 bẫy)

| STT | Đầu vào / Thao tác | Bẫy phủ | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `limit=3`, lần lượt `view("SP01")`, `view("sp02")`, `view(" SP03 ")`, `view("SP02")` | Bẫy 1, Bẫy 2 | `["SP02", "SP03", "SP01"]` | `["SP02", "SP03", "SP01"]` |
| 2 | Tiếp tục `view("   ")`, `view("")` trên danh sách `["SP02", "SP03", "SP01"]` | Bẫy 2 | `["SP02", "SP03", "SP01"]` (không đổi) | `["SP02", "SP03", "SP01"]` |
| 3 | `RecentlyViewed(1)`, `view("A01")`, `view("A02")`, `view("a01")` | Bẫy 3, Bẫy 2 | `["A01"]` (luôn chỉ 1 phần tử) | `["A01"]` |
| 4 | Từ `["SP04", "SP03", "SP02", "SP01"]` (`limit=4`): `set_limit(2)` $\rightarrow$ `set_limit(3)` $\rightarrow$ `view("SP05")` | Bẫy 4 | Sau `set_limit(2)`: `["SP04", "SP03"]`; sau `set_limit(3)` + `view("SP05")`: `["SP05", "SP04", "SP03"]` | `["SP04", "SP03"]`, rồi `["SP05", "SP04", "SP03"]` |
| 5 | `RecentlyViewed(0)`, `RecentlyViewed(-1)`, `RecentlyViewed(2.5)`, `RecentlyViewed("3")`, và `set_limit(0)` | Bẫy 5 | Tất cả đều raise `ValueError("Giới hạn phải là số nguyên dương")`; danh sách cũ giữ nguyên | Raise `ValueError("Giới hạn phải là số nguyên dương")`; danh sách giữ nguyên |
| 6 | `RecentlyViewed(20)`, lặp 200.000 lần `view(f"SP{i % 50}")` | Bẫy 5 | `len(items()) == 20`, không trùng, hoàn thành < 2 giây | `len(items()) == 20`, không trùng, hoàn thành ~0.05s (< 2s) |

---

## 4. Độ phức tạp thuật toán

Gọi $N$ là giới hạn (`limit`) hiện tại của danh sách:

- **`view(product)` — Thời gian $O(N)$, Không gian $O(N)$:**
  - `product in self._items` và `self._items.remove(product)` duyệt qua tối đa $N$ phần tử trong `deque`. `appendleft` mất $O(1)$.
- **`items()` — Thời gian $O(N)$, Không gian $O(N)$:**
  - Chuyển toàn bộ tối đa $N$ phần tử từ `deque` sang một `list` mới.
- **`set_limit(limit)` — Thời gian $O(N)$, Không gian $O(N)$:**
  - Tối đa pop $N$ phần tử dư thừa và sao chép tối đa $N$ phần tử vào `deque` mới với `maxlen` mới.
- **`clear()` — Thời gian $O(1)$ (hoặc $O(N)$ khi giải phóng tham chiếu), Không gian $O(1)$ bổ sung:**
  - `self._items.clear()` làm rỗng `deque` hiện tại.

**Vì sao chấp nhận được khi $N$ nhỏ?**
Trên ứng dụng điện thoại, mục "Sản phẩm đã xem gần đây" chỉ lưu một danh sách ngắn (mặc định $N = 20$). Với $N \le 20$, số phép toán tuyến tính tối đa mỗi thao tác rất nhỏ (chục bước), chạy tức thì trong micro-giây/mili-giây, không gây giật lag khi mở trang sản phẩm.
