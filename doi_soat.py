"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = str(code_text).strip().upper()
    valid_code = True
    if len(code) < 6 or code[0:2] != "VP":
        valid_code = False
    else:
        for ch in code[2:]:
            if ch < "0" or ch > "9":
                valid_code = False
                break
    if not valid_code:
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    
    for tx in book:
        if tx[0] == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    try:
        amount = int(str(amount_text).strip())
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên dương")

    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    count = len(book)
    total = 0
    for tx in book:
        total = total + tx[1]
    return (count, total)


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    diff_amount = []

    for tx_sys in system:
        code_sys = tx_sys[0]
        amt_sys = tx_sys[1]
        found = False
        for tx_bank in bank:
            if tx_bank[0] == code_sys:
                found = True
                if amt_sys != tx_bank[1]:
                    diff_amount.append((code_sys, amt_sys, tx_bank[1]))
                break
        if not found:
            only_system.append(code_sys)

    for tx_bank in bank:
        code_bank = tx_bank[0]
        found = False
        for tx_sys in system:
            if tx_sys[0] == code_bank:
                found = True
                break
        if not found:
            only_bank.append(code_bank)

    only_system.sort()
    only_bank.sort()
    diff_amount.sort()
    return (only_system, only_bank, diff_amount)


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    sys_sorted = system[:]
    bank_sorted = bank[:]
    sys_sorted.sort()
    bank_sorted.sort()

    only_system = []
    only_bank = []
    diff_amount = []

    i = 0
    j = 0
    n_sys = len(sys_sorted)
    n_bank = len(bank_sorted)

    while i < n_sys and j < n_bank:
        code_sys = sys_sorted[i][0]
        amt_sys = sys_sorted[i][1]
        code_bank = bank_sorted[j][0]
        amt_bank = bank_sorted[j][1]

        if code_sys < code_bank:
            only_system.append(code_sys)
            i = i + 1
        elif code_sys > code_bank:
            only_bank.append(code_bank)
            j = j + 1
        else:
            if amt_sys != amt_bank:
                diff_amount.append((code_sys, amt_sys, amt_bank))
            i = i + 1
            j = j + 1

    while i < n_sys:
        only_system.append(sys_sorted[i][0])
        i = i + 1

    while j < n_bank:
        only_bank.append(bank_sorted[j][0])
        j = j + 1

    return (only_system, only_bank, diff_amount)


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        sys_big, bank_big = make_big_books(n)

        def run_v1():
            reconcile_v1(sys_big, bank_big)

        def run_v2():
            reconcile_v2(sys_big, bank_big)

        ms_v1 = (timeit.timeit(run_v1, number=number) / number) * 1000
        ms_v2 = (timeit.timeit(run_v2, number=number) / number) * 1000
        results.append((n, ms_v1, ms_v2))
    return results