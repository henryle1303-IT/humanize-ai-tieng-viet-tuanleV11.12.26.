"""Kiểm tra toàn vẹn giữa bản gốc và bản viết lại, và hiển thị chỗ đã đổi.

Rút các dữ kiện cần giữ nguyên (số, trích dẫn, tên riêng, phủ định, mức chắc chắn) từ hai bản rồi đối chiếu.
Mất hoặc thêm số và trích dẫn là lỗi. Tên riêng, phủ định, mức chắc chắn đổi thì cần người xem lại.
"""
import difflib, re
from collections import Counter
from .core import protect

F = re.I | re.U
_NUM = re.compile(r"(?<![\w⟦])\d+(?:[.,]\d+)*\s?%?(?![\w⟧])")
_CITE = re.compile(r"^(?:\[\d|\(.*(?:19|20)\d{2}|“|\"|`|(?:Nghị|Thông|Quyết|Chỉ|Pháp|Bộ|Luật))", F)
_CAP = re.compile(r"[A-ZÀ-ỸĐ][\wÀ-ỹ]*")
_NEG = re.compile(r"(?<!\w)(không|chưa|chẳng|chả|đừng|chớ|chưa từng)(?!\w)", F)
_CERT = re.compile(r"(?<!\w)(có thể|có lẽ|có khả năng|dường như|hầu như|thường|đôi khi|một số|phần lớn|luôn luôn|luôn|chắc chắn|nhất định|tuyệt đối|bắt buộc|toàn bộ|mọi|tất cả|chỉ)(?!\w)", F)


def _norm_num(s):
    return re.sub(r"\s+", "", s)


def facts(text):
    prot, store = protect(text)
    f = {}
    f["so"] = Counter(_norm_num(m.group(0)) for m in _NUM.finditer(prot))
    f["trích dẫn, nguyên văn"] = Counter(" ".join(s.split()).lower() for s in store)
    # tên riêng: từ viết hoa không đứng đầu câu
    names = Counter()
    for sent in re.split(r"(?<=[.!?])\s+|\n+", prot):
        words = sent.split()
        for w in words[1:]:
            w = w.strip(".,;:!?()\"“”")
            if w[:1].isupper() and _CAP.fullmatch(w) and "⟦" not in w:
                names[w.lower()] += 1
    f["tên riêng"] = names
    f["phủ định"] = Counter(m.group(1).lower() for m in _NEG.finditer(prot))
    f["mức chắc chắn"] = Counter(m.group(1).lower() for m in _CERT.finditer(prot))
    return f


_SEVERE = {"so", "trích dẫn, nguyên văn"}


def verify(orig, new):
    """Trả về danh sách vấn đề: {nhom, muc ('lỗi' | 'kiểm tra'), mat, them}."""
    a, b = facts(orig), facts(new)
    out = []
    for k in a:
        mat = sorted((a[k] - b[k]).elements())
        them = sorted((b[k] - a[k]).elements())
        if mat or them:
            out.append({"nhom": k, "muc": "lỗi" if k in _SEVERE else "kiểm tra", "mat": mat, "them": them})
    return out


def report_verify(issues):
    if not issues:
        return "Toàn vẹn: đạt (số, trích dẫn, tên riêng, phủ định, mức chắc chắn đều giữ nguyên)."
    lines = []
    for i in issues:
        parts = []
        if i["mat"]:
            parts.append("mất: " + ", ".join(i["mat"]))
        if i["them"]:
            parts.append("thêm: " + ", ".join(i["them"]))
        lines.append(f"[{i['muc']}] {i['nhom']}: " + "; ".join(parts))
    n = sum(1 for i in issues if i["muc"] == "lỗi")
    head = f"Toàn vẹn: {n} lỗi, {len(issues) - n} chỗ cần xem lại." if n else f"Toàn vẹn: không có lỗi nặng, {len(issues)} chỗ cần xem lại."
    return head + "\n" + "\n".join(lines)


def _sents(t):
    return [s for s in re.split(r"(?<=[.!?])\s+|\n+", t) if s.strip()]


def _inline(a, b):
    aw, bw = a.split(), b.split()
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, aw, bw, autojunk=False).get_opcodes():
        if op == "equal":
            out.append(" ".join(aw[i1:i2]))
        else:
            if i2 > i1:
                out.append("[-" + " ".join(aw[i1:i2]) + "-]")
            if j2 > j1:
                out.append("{+" + " ".join(bw[j1:j2]) + "+}")
    return " ".join(out)


def diff(orig, new):
    """Bản đối chiếu theo câu: [-đã xoá-] {+đã thêm+}. Câu giữ nguyên chỉ đếm, không in."""
    a, b = _sents(orig), _sents(new)
    lines, same = [], 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            same += i2 - i1
        elif op == "replace" and (i2 - i1) == (j2 - j1):
            for x, y in zip(a[i1:i2], b[j1:j2]):
                lines.append(_inline(x, y))
        else:
            ax, bx = " ".join(a[i1:i2]), " ".join(b[j1:j2])
            lines.append(_inline(ax, bx))
    head = f"{len(lines)} chỗ đổi, {same} câu giữ nguyên."
    return head + ("\n\n" + "\n\n".join(lines) if lines else "")
