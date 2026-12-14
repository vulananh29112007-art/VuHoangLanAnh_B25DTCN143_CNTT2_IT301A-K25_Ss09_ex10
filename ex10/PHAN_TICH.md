# Phân tích và thiết kế: kiểm tra thẻ định dạng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `check_tags` | `text`: `str` | `None` (khi mọi thẻ mở/đóng khớp tên không phân biệt hoa thường, lồng đúng thứ tự LIFO, hoặc chuỗi không có thẻ hợp lệ). | Chuỗi `str` mô tả lỗi đầu tiên gặp phải:<br>- Lồng sai thứ tự / đóng sai tên (`<b>Giảm <i>50%</b></i>`, `<ul><li>Màu đen<li>Màu trắng</ul>`): `"Thẻ </ten> ở vị trí <pos> không khớp với <open> ở vị trí <open_pos>"`.<br>- Thẻ đóng thừa khi ngăn xếp rỗng (`Giá < 100k, </u>bảo hành`): `"Thẻ </ten> ở vị trí <pos> không có thẻ mở"`.<br>- Còn thẻ mở chưa đóng khi hết văn bản (`<b>Hàng <i>mới`): `"Thẻ <open> ở vị trí <open_pos> chưa đóng"`. |
| `review_message` | `text`: `str` | `"Hợp lệ (<t> thẻ)."` (`t` là tổng số thẻ tìm được, tính cả thẻ tự đóng như `<br/>`). | `"Từ chối: <dòng lỗi từ check_tags>"`. |

## 2. Ngăn xếp lưu gì; chạy tay

- **Ngăn xếp lưu gì:** Lưu bộ `(vị_trí, tên_thẻ_chữ_thường)` của các thẻ mở (`<ten>`) chưa được đóng. Cần lưu `vị_trí` (chỉ số của dấu `<`) để báo đúng tọa độ khi có lỗi và chuẩn hóa tên thẻ về chữ thường (`.lower()`) để so sánh không phân biệt hoa/thường (`<B>` khớp `</b>`) cũng như xuất tên thẻ mở bằng chữ thường theo đúng định dạng lỗi. Thẻ tự đóng (`<ten/>`) không đẩy vào ngăn xếp.
- **Chạy tay trên chuỗi:** `"<b>Giảm <i>50%</b></i>"`

| Thẻ (vị trí) | Ngăn xếp sau thẻ |
|---|---|
| `<b>` (0) | `[(0, "b")]` |
| `<i>` (8) | `[(0, "b"), (8, "i")]` |
| `</b>` (14) | `[(0, "b")]` (pop `(8, "i")` không khớp `"b"`, dừng và trả về `"Thẻ </b> ở vị trí 14 không khớp với <i> ở vị trí 8"`) |
| `</i>` (18) | Không duyệt tới vì đã trả về lỗi đầu tiên tại vị trí `14` |

## 3. Ba kiểu sai và ba thông báo

| Kiểu sai | Tình huống | Thông báo lỗi |
|---|---|---|
| **1. Đóng không khớp loại** | Gặp thẻ đóng `</ten>` tại `pos`, lấy đỉnh `(open_pos, open_name)` ra nhưng `open_name != close_name` | `"Thẻ </ten> ở vị trí <pos> không khớp với <open_name> ở vị trí <open_pos>"` |
| **2. Đóng khi ngăn xếp rỗng** | Gặp thẻ đóng `</ten>` tại `pos` nhưng ngăn xếp đang rỗng | `"Thẻ </ten> ở vị trí <pos> không có thẻ mở"` |
| **3. Hết chuỗi nhưng còn thẻ mở** | Duyệt hết văn bản nhưng ngăn xếp vẫn còn thẻ mở chưa đóng | `"Thẻ <open_name> ở vị trí <open_pos> chưa đóng"` |

## 4. Thẻ chưa đóng: báo thẻ nào

- Khi hết mô tả mà còn nhiều thẻ mở chưa đóng (ví dụ `"<b>Hàng <i>mới"` $\rightarrow$ ngăn xếp còn `[(0, "b"), (8, "i")]`), hệ thống báo **thẻ mở sau cùng nằm ở đỉnh ngăn xếp (`<i>` ở vị trí `8`)**.
- Theo nguyên tắc lồng nhau LIFO, thẻ mở sau cùng nằm ở lớp trong cùng nên bắt buộc phải được đóng trước tiên ngay tại cuối văn bản; chỉ khi đóng xong thẻ trong cùng thì thẻ bao ngoài mới có thể đóng hợp lệ.

## 5. Phản biện đề xuất chỉ đếm số thẻ & mở rộng thuộc tính

- **Mô tả làm sai cách chỉ đếm số thẻ mở và số thẻ đóng từng tên:**
  - Ví dụ: `"<b><i>Giảm giá</b></i>"` hoặc `"</b><b>"`. Cả hai mô tả đều có số thẻ mở bằng số thẻ đóng cho từng tên thẻ, nhưng thứ tự lồng hoặc thứ tự đóng/mở bị sai nên thực chất không hợp lệ.
- **Nếu cho phép thuộc tính trong thẻ (ví dụ `<a href=...>`):**
  - **Phần phải đổi:** Mở rộng hàm tách thẻ `find_tags` để nhận diện phần thuộc tính sau tên thẻ bên trong `<...>`, và trong `check_tags` tách lấy phần tên thẻ trước khoảng trắng đầu tiên (`tag[1:-1].split()[0].lower()`) khi đẩy vào ngăn xếp.
  - **Phần giữ nguyên:** Thuật toán kiểm tra lồng nhau bằng ngăn xếp (push thẻ mở, pop so khớp tên với thẻ đóng, bỏ qua thẻ tự đóng, kiểm tra rỗng cuối chuỗi) và hàm `review_message`.

## 6. Bộ dữ liệu thử

| Mô tả | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `"<b>Tai nghe</b> <i>chống ồn</i><br/>Pin <b>30 giờ</b>"` | `None` / `"Hợp lệ (7 thẻ)."` | `None` / `"Hợp lệ (7 thẻ)."` |
| `"<b>Giảm <i>50%</b></i>"` | `"Thẻ </b> ở vị trí 14 không khớp với <i> ở vị trí 8"` | `"Thẻ </b> ở vị trí 14 không khớp với <i> ở vị trí 8"` |
| `"Giá < 100k, </u>bảo hành 12 tháng"` | `"Thẻ </u> ở vị trí 12 không có thẻ mở"` | `"Thẻ </u> ở vị trí 12 không có thẻ mở"` |
| `"<ul><li>Màu đen<li>Màu trắng</ul>"` | `"Thẻ </ul> ở vị trí 28 không khớp với <li> ở vị trí 15"` | `"Thẻ </ul> ở vị trí 28 không khớp với <li> ở vị trí 15"` |
| `"<b>Hàng <i>mới"` | `"Thẻ <i> ở vị trí 8 chưa đóng"` | `"Thẻ <i> ở vị trí 8 chưa đóng"` |
| `"<B>Hàng chính hãng</b>"` | `None` / `"Hợp lệ (2 thẻ)."` | `None` / `"Hợp lệ (2 thẻ)."` |
| `"<b>" * 20000 + "x" + "</b>" * 20000` | `None` (không lỗi đệ quy) | `None` |

## 7. Độ phức tạp

Gọi $n$ là độ dài chuỗi `text` và $t$ là số lượng thẻ trích xuất được ($t \le \frac{n}{3}$):

- **Thời gian: $O(n)$** — `find_tags(text)` duyệt qua chuỗi một lượt mất $O(n)$; `check_tags(text)` duyệt qua $t$ thẻ, mỗi thao tác `append`/`pop` cuối list tốn $O(1)$ nên mất $O(t)$. Tổng chi phí là $O(n + t) = O(n)$.
- **Bộ nhớ phụ: $O(n)$** — Danh sách `tags` lưu $t$ phần tử và ngăn xếp `stack` lưu tối đa $t$ thẻ mở lồng nhau; trong trường hợp xấu nhất $t = O(n)$ nên bộ nhớ phụ là $O(n)$.