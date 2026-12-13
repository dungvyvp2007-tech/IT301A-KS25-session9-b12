"""Mục "Sản phẩm đã xem gần đây" trên ứng dụng Tiki, dùng deque có giới hạn."""


from collections import deque


def _validate_limit(limit):
    """Kiểm tra giới hạn phải là số nguyên dương."""
    if type(limit) is not int or limit < 1:
        raise ValueError("Giới hạn phải là số nguyên dương")


def _normalize_product(product):
    """Chuẩn hóa mã sản phẩm; trả về None nếu rỗng hoặc chỉ có khoảng trắng."""
    if not isinstance(product, str):
        return None
    code = product.strip().upper()
    return code if code else None


class RecentlyViewed:
    """Giữ tối đa limit sản phẩm đã xem gần nhất, mới nhất trước; xem lại sản phẩm đã có thì đưa nó lên đầu."""

    def __init__(self, limit):
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")
        self._items = deque(maxlen=limit)          # mới nhất ở bên trái

    def view(self, product):
        """Ghi nhận khách vừa xem product (mã đã bỏ khoảng trắng hai đầu và đổi sang chữ in hoa)."""
        code = _normalize_product(product)
        if code is None:
            return

        # Duyệt tối đa N phần tử (O(N)) để xóa mã cũ nếu đã tồn tại, tránh trùng lặp.
        if code in self._items:
            self._items.remove(code)
        # Thêm vào bên trái (O(1)); deque tự đẩy phần tử cũ nhất ở bên phải nếu vượt maxlen.
        self._items.appendleft(code)

    def items(self):
        """List mã sản phẩm, mới nhất trước."""
        # Trả về list mới (O(N)) để người dùng không sửa trực tiếp deque nội bộ.
        return list(self._items)

    def set_limit(self, limit):
        """Đổi giới hạn; giới hạn nhỏ hơn thì chỉ giữ các sản phẩm mới nhất."""
        _validate_limit(limit)

        # maxlen của deque không sửa trực tiếp được nên tạo deque mới với maxlen mới (O(N)).
        while len(self._items) > limit:
            self._items.pop()                      # bỏ phần tử cũ nhất ở bên phải
        self._items = deque(self._items, maxlen=limit)

    def clear(self):
        """Xóa toàn bộ lịch sử xem."""
        self._items.clear()


if __name__ == "__main__":
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        history.view(product)
        print(f"Xem {product!r:9} -> {history.items()}")
    history.set_limit(2)
    print("Giới hạn 2:", history.items())
    history.set_limit(5)
    history.view("SP09")
    print("Giới hạn 5, xem SP09:", history.items())
