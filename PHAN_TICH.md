# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Phân tích Input/Output

| Phương thức | Đầu vào | Kết quả trả về |
|---|---|---|
| `record(code, title)` | `code`, `title` là chuỗi; bỏ khoảng trắng ở hai đầu và đổi `code` thành chữ hoa. | Bài mới: `"Đã ghi: MÃ_BÀI - TÊN_BÀI"`. Bài đã có nhưng không ở đầu: `"Đã đưa lên đầu: MÃ_BÀI - TÊN_BÀI"`. Bài đã ở đầu: `"Bài MÃ_BÀI đang ở đầu lịch sử."`. Bài mới khi đã đủ `limit`: `"Đã ghi: MÃ_BÀI_MỚI - TÊN_BÀI_MỚI (bỏ bài cũ nhất: MÃ_BÀI_CŨ - TÊN_BÀI_CŨ)"`. |
| `remove_song(code)` | `code` là chuỗi; bỏ khoảng trắng ở hai đầu và đổi thành chữ hoa. | Tìm thấy: `"Đã xóa khỏi lịch sử: MÃ_BÀI - TÊN_BÀI"`. Không tìm thấy: `"Không tìm thấy bài MÃ_BÀI trong lịch sử."`; danh sách không đổi. |
| `to_lines()` | Không có tham số. | Danh sách chuỗi đánh số từ `head` theo `next`, ví dụ `["1. ZM003 - Đường về nhà", ...]`. Nếu rỗng: `["Chưa có lịch sử nghe."]`. |
| `to_lines_oldest_first()` | Không có tham số. | Danh sách chuỗi đánh số từ `tail` theo `prev`, ví dụ `["1. ZM001 - Bình minh trên phố", ...]`. Nếu rỗng: `["Chưa có lịch sử nghe."]`. |

### Năm bẫy dữ liệu cần xử lý

1. **Mã thường và khoảng trắng thừa:** `record("  zm002 ", " Mưa đêm ")` trả về `"Đã ghi: ZM002 - Mưa đêm"`; dữ liệu lưu cũng đã chuẩn hóa.
2. **Nghe lại bài cũ:** Nếu mã đã có nhưng node không phải `head`, không tạo node mới. Gỡ chính node đó khỏi vị trí hiện tại rồi đưa lên đầu; `size` không đổi. Ví dụ bài `ZM001` ở cuối trả về `"Đã đưa lên đầu: ZM001 - Bình minh trên phố"` và `tail` lùi về node trước nó.
3. **Nghe lại bài đang ở đầu:** Không sửa danh sách, trả về `"Bài ZM003 đang ở đầu lịch sử."`.
4. **Vượt giới hạn:** Khi thêm bài mới mà đã có đủ `limit` bài, bỏ node ở `tail`, rồi thêm node mới ở `head`. Ví dụ giới hạn 3 trả về `"Đã ghi: ZM004 - Phố cũ (bỏ bài cũ nhất: ZM001 - Bình minh trên phố)"`.
5. **Xóa không tìm thấy hoặc xóa ở biên:** Mã không tồn tại trả thông báo không tìm thấy và giữ nguyên trạng thái. Xóa ở `head`, `tail`, node giữa, hoặc node duy nhất đều phải cập nhật đúng hai đầu, các liên kết và `size`; sau khi xóa node duy nhất, danh sách rỗng vẫn phải nhận bài mới được.

## 2. Đề xuất giải pháp và sơ đồ con trỏ

Lớp dùng ba helper để tập trung các thao tác liên kết:

- `_find_node(code)`: duyệt từ `head` để tìm node theo mã đã chuẩn hóa.
- `_detach_node(node)`: gỡ node khỏi vị trí hiện tại, nối hai node hàng xóm (nếu có), sửa `head`/`tail`, đặt `node.prev` và `node.next` về `None`, rồi giảm `size`.
- `_prepend_node(node)`: nối node vào trước `head` hiện tại; nếu danh sách rỗng thì node đồng thời là `head` và `tail`; tăng `size`.

Với `A` là node trước, `X` là node cần gỡ, `B` là node sau:

```text
Node duy nhất:
  head, tail
    \     /
      [X]
  Sau: head = None, tail = None

Ở đầu:
  head                 tail
   |                    |
  [X] <-> [B] <-> ... <-> [Z]
  Sau: head = B, B.prev = None

Ở giữa:
  head                           tail
   |                              |
  ... <-> [A] <-> [X] <-> [B] <-> ...
  Sau: A.next = B, B.prev = A

Ở cuối:
  head                 tail
   |                    |
  [A] <-> ... <-> [X]
  Sau: tail = A, A.next = None
```

Các cập nhật tương ứng khi gọi `_detach_node(X)`:

| Trường hợp | Cập nhật liên kết / đầu danh sách |
|---|---|
| Node duy nhất | `head = None`, `tail = None`. |
| Node ở đầu | Vì `X.prev is None`, đặt `head = X.next`; nếu node sau tồn tại, đặt `X.next.prev = None`. Nếu không có node sau thì cũng đặt `tail = None` (trường hợp duy nhất). |
| Node ở giữa | Đặt `X.prev.next = X.next` và `X.next.prev = X.prev`. `head` và `tail` không đổi. |
| Node ở cuối | Vì `X.next is None`, đặt `tail = X.prev`; nếu node trước tồn tại, đặt `X.prev.next = None`. Nếu không có node trước thì cũng đặt `head = None` (trường hợp duy nhất). |

Sau khi nối lại/gỡ node, luôn tách liên kết cũ bằng cách đặt `X.prev = None`, `X.next = None`. `_detach_node` và `_prepend_node` mỗi hàm tự cập nhật `size`; vì thế di chuyển node cũ gọi cả hai hàm và giữ nguyên tổng `size`.

## 3. Thiết kế thuật toán `record(code, title)`

1. Chuẩn hóa `code` và `title`, rồi tạo chuỗi bài `"MÃ_BÀI - TÊN_BÀI"`.
2. Tìm node theo mã:
   - Nếu tìm thấy đúng `head`, không đổi liên kết; trả `"Bài MÃ_BÀI đang ở đầu lịch sử."`.
   - Nếu tìm thấy node khác `head`, gọi `_detach_node(node)`, sau đó `_prepend_node(node)` để tái sử dụng node; trả `"Đã đưa lên đầu: ..."` .
3. Nếu không tìm thấy (bài mới):
   - Nếu `size >= limit`, lưu chuỗi ở `tail` làm bài bị bỏ và gọi `_detach_node(tail)`.
   - Tạo một `Node` mới rồi gọi `_prepend_node(node)`.
   - Nếu vừa bỏ bài cũ, trả thông báo có phần `(bỏ bài cũ nhất: ...)`; nếu không, trả thông báo `"Đã ghi: ..."` thông thường.

Tìm bài là bước duy nhất trong `record` cần duyệt danh sách. Gỡ node đã biết, thêm vào đầu và bỏ `tail` đều không cần duyệt.

## 4. Phân tích độ phức tạp (Big-O)

Gọi `n` là số bài đang có trong lịch sử:

| Phương thức | Thời gian | Giải thích |
|---|---:|---|
| `record` | `O(n)` | `_find_node` duyệt tối đa `n` node. Khi đã tìm thấy, gỡ/chèn node hoặc bỏ `tail` đều `O(1)`. Nếu không tìm thấy thì việc thêm mới và xử lý giới hạn là `O(1)` sau bước tìm. |
| `remove_song` | `O(n)` | Tìm mã bằng duyệt tuyến tính `O(n)`; gỡ node đã tìm thấy `O(1)`. |
| `to_lines` | `O(n)` | Thăm mỗi node đúng một lần từ `head` đến `tail`. |
| `to_lines_oldest_first` | `O(n)` | Thăm mỗi node đúng một lần từ `tail` đến `head`. |

Trong `record`, `_find_node` là phần `O(n)`. `_detach_node`, `_prepend_node` và thao tác bỏ node ở `tail` là `O(1)` vì mỗi thao tác chỉ cập nhật một số liên kết, không tìm kiếm thêm.
