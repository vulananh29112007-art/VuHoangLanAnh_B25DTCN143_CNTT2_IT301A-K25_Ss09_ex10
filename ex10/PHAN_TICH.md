# Phân tích và thiết kế: kiểm tra thẻ định dạng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `check_tags` | `text`: `str` (chuỗi mô tả sản phẩm do người bán nhập). | `None` (khi mọi thẻ mở/đóng khớp tên, đúng thứ tự lồng nhau LIFO, hoặc chuỗi không chứa thẻ nào). | Chuỗi `str` mô tả **lỗi đầu tiên** gặp phải:<br>- Đóng thẻ khi ngăn xếp rỗng (`Giá < 100k, </u>...`).<br>- Đóng sai tên hoặc sai hoa/thường (`<b><i></b></i>`, `<B></b>`).<br>- Còn thẻ mở chưa đóng khi hết chuỗi (`<ul><li>Màu đen<li>Màu trắng</ul>`). |
| `review_message` | `text`: `str` | `"Hợp lệ"` | `"Lỗi định dạng: <mô tả lỗi từ check_tags>"` |

## 2. Ngăn xếp lưu gì; chạy tay

- **Ngăn xếp (`stack`) lưu gì?**
  - Lưu các cặp `(vị_trí, tên_thẻ)` của những **thẻ mở (`<ten>`)** đang chờ được đóng, theo nguyên tắc **LIFO (Vào sau, Ra trước)**: thẻ mở nào xuất hiện sau cùng thì phải được đóng đầu tiên.
  - Các thẻ tự đóng (`<ten/>`, ví dụ `<br/>`) không cần thẻ đóng đi kèm nên bỏ qua, không đẩy vào ngăn xếp. Các ký tự `<` đứng rời rạc như `"Giá < 100k"` đã được `find_tags` lọc bỏ từ đầu.

- **Chạy tay trên mẫu hợp lệ:** `"<b>Tai nghe</b> <i>chống ồn</i><br/>Pin <b>30 giờ</b>"`

| Thẻ (vị trí) | Loại thẻ & Hành động | Ngăn xếp sau thẻ |
|---|---|---|
| `<b>` (0) | Thẻ mở $\rightarrow$ đẩy `(0, "b")` vào ngăn xếp | `[(0, "b")]` |
| `</b>` (11) | Thẻ đóng $\rightarrow$ lấy đỉnh `(0, "b")` ra, khớp `"b" == "b"` | `[]` |
| `<i>` (16) | Thẻ mở $\rightarrow$ đẩy `(16, "i")` vào ngăn xếp | `[(16, "i")]` |
| `</i>` (27) | Thẻ đóng $\rightarrow$ lấy đỉnh `(16, "i")` ra, khớp `"i" == "i"` | `[]` |
| `<br/>` (31) | Thẻ tự đóng $\rightarrow$ hợp lệ ngay, không đổi ngăn xếp | `[]` |
| `<b>` (40) | Thẻ mở $\rightarrow$ đẩy `(40, "b")` vào ngăn xếp | `[(40, "b")]` |
| `</b>` (49) | Thẻ đóng $\rightarrow$ lấy đỉnh `(40, "b")` ra, khớp `"b" == "b"` | `[]` (kết thúc rỗng $\rightarrow$ trả `None`) |

## 3. Ba kiểu sai và ba thông báo

1. **Kiểu sai 1 — Thẻ đóng thừa (ngăn xếp đang rỗng):**
   - *Tình huống:* Gặp thẻ đóng `</ten>` tại `pos` nhưng `stack` đang rỗng (chưa từng mở thẻ nào hoặc mọi thẻ mở trước đó đã đóng hết).
   - *Thông báo:* `"Thẻ đóng </ten> tại vị trí <pos> không có thẻ mở tương ứng"`
2. **Kiểu sai 2 — Đóng sai thẻ hoặc lồng chéo thứ tự (hoặc sai chữ hoa/thường):**
   - *Tình huống:* Lấy đỉnh ngăn xếp `(open_pos, open_name)` ra so sánh với `close_name` nhưng `open_name != close_name` (ví dụ `<b><i></b></i>` hoặc `<B></b>`).
   - *Thông báo:* `"Thẻ đóng </ten> tại vị trí <pos> không khớp với thẻ mở <open_name> tại vị trí <open_pos>"`
3. **Kiểu sai 3 — Thiếu thẻ đóng khi đã hết văn bản:**
   - *Tình huống:* Đã duyệt qua toàn bộ danh sách thẻ nhưng `stack` vẫn còn phần tử chưa được đóng.
   - *Thông báo:* `"Thẻ mở <open_name> tại vị trí <open_pos> chưa được đóng"`

## 4. Thẻ chưa đóng: báo thẻ nào

- Khi duyệt hết chuỗi mà ngăn xếp vẫn còn thẻ mở (ví dụ `"<ul><li>Màu đen<li>Màu trắng</ul>"`, khi gặp `</ul>` thì đỉnh ngăn xếp đang là `<li>` nên đã bắt ngay lỗi lồng sai ở kiểu 2; còn nếu chuỗi là `"<ul><li>Màu đen"` thì kết thúc vòng lặp ngăn xếp còn `[(0, "ul"), (4, "li")]`):
- Hệ thống báo **thẻ mở nằm ở đỉnh ngăn xếp (`stack[-1]`) — tức thẻ mở gần nhất chưa được đóng**, vì theo cấu trúc lồng nhau của tài liệu, thẻ mở sau cùng là thẻ bắt buộc phải được đóng trước tiên ngay tại vị trí kết thúc chuỗi.

## 5. Bộ dữ liệu thử

| Mô tả | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `"<b>Tai nghe</b> <i>chống ồn</i><br/>Pin <b>30 giờ</b>"` | `None` / `"Hợp lệ"` | Đạt |
| `"<b>Giảm <i>50%</b></i>"` | Lỗi `</b>` tại vị trí 12 không khớp với `<i>` tại vị trí 9 | Đạt |
| `"Giá < 100k, </u>bảo hành 12 tháng"` | Lỗi `</u>` tại vị trí 12 không có thẻ mở tương ứng (`<` ở `100k` không tính là thẻ) | Đạt |
| `"<B>Hàng chính hãng</b>"` | Lỗi `</b>` tại vị trí 18 không khớp với `<B>` tại vị trí 0 (phân biệt hoa/thường) | Đạt |
| `"<ul><li>Màu đen<li>Màu trắng</ul>"` | Lỗi `</ul>` tại vị trí 28 không khớp với `<li>` tại vị trí 16 | Đạt |
| `"Không có thẻ nào"` và `""` (chuỗi rỗng) | `None` / `"Hợp lệ"` | Đạt |

## 6. Độ phức tạp

Gọi $n$ là độ dài chuỗi mô tả `text` và $m$ là số lượng thẻ tìm được ($m \le \frac{n}{3}$):

- **Thời gian: $O(n)$**
  - Hàm `find_tags(text)` duyệt qua chuỗi đúng một lượt để trích xuất các thẻ hợp lệ tốn $O(n)$.
  - Vòng lặp kiểm tra trong `check_tags` duyệt qua $m$ thẻ; mỗi thẻ thực hiện thao tác `append` hoặc `pop` trên cuối list (ngăn xếp) tốn $O(1)$ nên tổng chi phí kiểm tra là $O(m) \le O(n)$.
- **Bộ nhớ phụ: $O(n)$**
  - Danh sách `tags` và ngăn xếp `stack` lưu tối đa $m$ phần tử, trong trường hợp xấu nhất (chuỗi toàn các thẻ mở liên tiếp) tốn bộ nhớ tỉ lệ tuyến tính với độ dài đầu vào $O(n)$.
```[cite: 33, 34]