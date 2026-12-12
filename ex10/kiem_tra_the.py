"""Kiểm tra thẻ định dạng trong mô tả sản phẩm người bán đăng lên Tiki."""


def find_tags(text):
    """Có sẵn. List các bộ (vị trí, thẻ) theo thứ tự xuất hiện; thẻ là chuỗi dạng <ten>, </ten> hoặc <ten/> với ten chỉ gồm chữ cái."""
    tags = []
    i = 0
    while i < len(text):
        if text[i] == "<":
            end = text.find(">", i)
            if end != -1:
                inner = text[i + 1:end]
                core = inner[1:] if inner.startswith("/") else inner
                core = core[:-1] if core.endswith("/") and not inner.startswith("/") else core
                if core.isalpha():
                    tags.append((i, text[i:end + 1]))
                    i = end + 1
                    continue
        i += 1
    return tags


def check_tags(text):
    """None nếu mọi thẻ mở, đóng đúng cặp và đúng thứ tự lồng; ngược lại là dòng mô tả lỗi đầu tiên."""
    tags = find_tags(text)
    stack = []  # Lưu các bộ (vị_trí, tên_thẻ) của những thẻ mở đang chờ đóng

    for pos, tag in tags:
        # 1. Thẻ tự đóng (<br/>, <hr/>...): hợp lệ ngay, không đẩy vào ngăn xếp
        if tag.endswith("/>"):
            continue

        # 2. Thẻ đóng (</ten>)
        if tag.startswith("</"):
            close_name = tag[2:-1]
            # Lỗi 1: Thẻ đóng thừa khi ngăn xếp đang rỗng
            if not stack:
                return f"Thẻ đóng {tag} tại vị trí {pos} không có thẻ mở tương ứng"

            open_pos, open_name = stack.pop()
            # Lỗi 2: Thẻ đóng không khớp tên (hoặc sai chữ hoa/thường) với thẻ mở gần nhất
            if open_name != close_name:
                return (
                    f"Thẻ đóng {tag} tại vị trí {pos} không khớp với "
                    f"thẻ mở <{open_name}> tại vị trí {open_pos}"
                )

        # 3. Thẻ mở (<ten>)
        else:
            open_name = tag[1:-1]
            stack.append((pos, open_name))

    # Lỗi 3: Duyệt hết chuỗi nhưng vẫn còn thẻ mở chưa được đóng
    if stack:
        open_pos, open_name = stack[-1]
        return f"Thẻ mở <{open_name}> tại vị trí {open_pos} chưa được đóng"

    return None


def review_message(text):
    """Dòng kết quả duyệt mô tả."""
    error = check_tags(text)
    if error is None:
        return "Hợp lệ"
    return f"Lỗi định dạng: {error}"


if __name__ == "__main__":
    samples = [
        "<b>Tai nghe</b> <i>chống ồn</i><br/>Pin <b>30 giờ</b>",
        "<b>Giảm <i>50%</b></i>",
        "Giá < 100k, </u>bảo hành 12 tháng",
        "<B>Hàng chính hãng</b>",
        "<ul><li>Màu đen<li>Màu trắng</ul>",
        "Không có thẻ nào",
    ]
    for text in samples:
        print(review_message(text))