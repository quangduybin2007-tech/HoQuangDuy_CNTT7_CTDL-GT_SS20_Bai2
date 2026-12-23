"""Hợp nhất đơn flash sale từ hai máy chủ của Shopee: hai giải pháp cùng kết quả, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_servers():
    """Có sẵn. Dữ liệu mẫu: hai máy chủ, mỗi máy chủ là list (thời điểm, mã đơn, số lượng) đã xếp theo thời điểm."""
    server_a = [("10:00:01", "SP10001", 2), ("10:00:03", "SP10004", 1), ("10:00:03", "SP10005", 3), ("10:00:07", "SP10008", 1)]
    server_b = [("10:00:02", "SP10002", 1), ("10:00:03", "SP10003", 2), ("10:00:05", "SP10006", 2), ("10:00:06", "SP10007", 1)]
    return server_a, server_b


def _merge_count(left, right):
    """Trộn ổn định, chọn nửa trái trước khi thời điểm bằng nhau."""
    merged = []
    i = j = comparisons = 0
    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged, comparisons


def _sort_count(items):
    if len(items) <= 1:
        return list(items), 0
    middle = len(items) // 2
    left, left_count = _sort_count(items[:middle])
    right, right_count = _sort_count(items[middle:])
    merged, comparisons = _merge_count(left, right)
    return merged, left_count + right_count + comparisons


def merge_v1(server_a, server_b):
    """Giải pháp 1: nối hai máy chủ (A trước) rồi Merge sort tự viết theo thời điểm; trả (list MỚI, số phép so sánh).

    Cùng thời điểm thì đơn của máy chủ A trước; không sửa hai máy chủ.
    """
    return _sort_count(list(server_a) + list(server_b))


def merge_v2(server_a, server_b):
    """Giải pháp 2: cùng kết quả với merge_v1 nhưng chỉ đi qua hai máy chủ một lần (không xếp lại); trả (list MỚI, số phép so sánh)."""
    return _merge_count(server_a, server_b)


def choose(which):
    """Trả hàm hợp nhất của giải pháp which ("1" hoặc "2")."""
    which = which.strip()
    if which == "1":
        return merge_v1
    if which == "2":
        return merge_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def allocate(merged, stock_text):
    """Phân bổ stock sản phẩm theo thứ tự đơn: mỗi đơn nhận min(số lượng, hàng còn lại); trả list (mã đơn, số nhận) của các đơn được giao."""
    error = "Số hàng phải là số nguyên từ 1 đến 100000"
    stock_text = stock_text.strip()
    try:
        if not stock_text.isascii() or not stock_text.isdigit():
            raise ValueError
        stock = int(stock_text)
    except ValueError:
        raise ValueError(error) from None
    if not 1 <= stock <= 100000:
        raise ValueError(error)
    result = []
    for _, code, quantity in merged:
        if stock == 0:
            break
        received = min(quantity, stock)
        if received > 0:
            result.append((code, received))
            stock -= received
    return result


def benchmark(sizes=(2000, 4000, 8000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, so sánh giải pháp 1, so sánh giải pháp 2); hai máy chủ n/2 đơn, hạt giống 18."""
    result = []
    for n in sizes:
        rng = random.Random(18)
        server_a = make_fake_server(rng, n // 2, "A")
        server_b = make_fake_server(rng, n - n // 2, "B")
        _, comparisons_1 = merge_v1(server_a, server_b)
        _, comparisons_2 = merge_v2(server_a, server_b)
        v1_ms = timeit.timeit(lambda: merge_v1(server_a, server_b), number=1) * 1000
        v2_ms = timeit.timeit(lambda: merge_v2(server_a, server_b), number=1) * 1000
        result.append((n, v1_ms, v2_ms, comparisons_1, comparisons_2))
    return result


def make_fake_server(rng, count, prefix):
    """Có sẵn. Máy chủ giả: count đơn, thời điểm tăng dần (mỗi đơn cách đơn trước 0 đến 2 giây)."""
    second, out = 36000, []
    for k in range(count):
        second += rng.randint(0, 2)
        out.append(("%02d:%02d:%02d" % (second // 3600, second // 60 % 60, second % 60), prefix + "%06d" % k, rng.randint(1, 3)))
    return out
