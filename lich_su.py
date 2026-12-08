"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        code = code.strip().upper()
        title = title.strip()
        song = f"{code} - {title}"
        node = self._find_node(code)

        if node is not None:
            if node is self.head:
                return f"Bài {code} đang ở đầu lịch sử."

            self._detach_node(node)
            self._prepend_node(node)
            return f"Đã đưa lên đầu: {node.value}"

        oldest_song = None
        if self.size >= self.limit:
            oldest_song = self.tail.value
            self._detach_node(self.tail)

        self._prepend_node(Node(song))
        if oldest_song is not None:
            return f"Đã ghi: {song} (bỏ bài cũ nhất: {oldest_song})"
        return f"Đã ghi: {song}"

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        code = code.strip().upper()
        node = self._find_node(code)
        if node is None:
            return f"Không tìm thấy bài {code} trong lịch sử."

        song = node.value
        self._detach_node(node)
        return f"Đã xóa khỏi lịch sử: {song}"

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        if self.head is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        node = self.head
        number = 1
        while node is not None:
            lines.append(f"{number}. {node.value}")
            number += 1
            node = node.next
        return lines

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        if self.tail is None:
            return ["Chưa có lịch sử nghe."]

        lines = []
        node = self.tail
        number = 1
        while node is not None:
            lines.append(f"{number}. {node.value}")
            number += 1
            node = node.prev
        return lines

    def _find_node(self, code):
        """Tìm node theo mã bài đã chuẩn hóa."""
        node = self.head
        while node is not None:
            stored_code = node.value.split(" - ", 1)[0]
            if stored_code == code:
                return node
            node = node.next
        return None

    def _detach_node(self, node):
        """Gỡ một node khỏi danh sách và cập nhật size."""
        if node.prev is None:
            self.head = node.next
        else:
            node.prev.next = node.next

        if node.next is None:
            self.tail = node.prev
        else:
            node.next.prev = node.prev

        # Tách node khỏi các liên kết cũ để có thể nối lại an toàn.
        node.prev = None
        node.next = None
        self.size -= 1

    def _prepend_node(self, node):
        """Đưa một node đã tách vào đầu danh sách."""
        # Nối node mới trước head cũ, hoặc đặt cả head và tail nếu danh sách rỗng.
        node.prev = None
        node.next = self.head
        if self.head is None:
            self.tail = node
        else:
            self.head.prev = node
        self.head = node
        self.size += 1


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
