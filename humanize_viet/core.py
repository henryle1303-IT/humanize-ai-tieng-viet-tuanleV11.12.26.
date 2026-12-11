import math
import re, unicodedata
from collections import Counter
from .rules import DELETE, DELETE_SENTENCE, REPLACE, DETECT
from . import lexicon as L
from . import modes as M

F = re.IGNORECASE

# ---------- bảo vệ nguyên văn ----------
_PROTECT = [
    r"“[^”\n]*”",
    r'"[^"\n]*"',
    r"`[^`\n]*`",
    r"\[\d+(?:\s*[,–-]\s*\d+)*\]",
    r"\((?:[^()\n]{0,60}?\b(?:19|20)\d{2}[a-z]?)\)",
    r"(?:Nghị định|Thông tư|Quyết định|Nghị quyết|Chỉ thị|Pháp lệnh)(?:\s+số)?\s+\d+[\w/\-ĐđÂâÔôƯư]*",
    r"(?:Bộ luật|Luật)\s+[A-ZÀ-Ỹ][^\W\d_]*(?:\s+[^\W\d_]+){0,3}",
]
_PROTECT_RE = re.compile("|".join(f"(?:{p})" for p in _PROTECT))
_PH = re.compile("⟦(\\d+)⟧")


def protect(text):
    store = []

    def sub(m):
        store.append(m.group(0))
        return f"⟦{len(store) - 1}⟧"
    return _PROTECT_RE.sub(sub, text), store


def restore(text, store):
    return _PH.sub(lambda m: store[int(m.group(1))], text)


# ---------- từ điển đã biên dịch ----------
def _part_re(part):
    out = []
    for tok in part.split():
        if tok.startswith("[") and tok.endswith("]"):
            out.append(r"(?:" + re.escape(tok[1:-1]) + r"\s+)?")
        else:
            out.append(re.escape(tok) + r"\s+")
    return re.sub(r"\\s\+$", "", "".join(out))


_TONE = {"oá": "óa", "oà": "òa", "oả": "ỏa", "oã": "õa", "oạ": "ọa", "oé": "óe", "oè": "òe", "oẻ": "ỏe",
         "oẽ": "õe", "oẹ": "ọe", "uý": "úy", "uỳ": "ùy", "uỷ": "ủy", "uỹ": "ũy", "uỵ": "ụy"}
_TONE.update({k.upper(): v.upper() for k, v in list(_TONE.items())})
_TONE.update({k[0].upper() + k[1]: v[0].upper() + v[1] for k, v in list(_TONE.items()) if k.islower()})
_TONE_RE = re.compile("(" + "|".join(_TONE) + r")(?!\w)")


def tone_norm(s):
    """Thống nhất cách bỏ dấu kiểu cũ và mới ở cuối âm tiết (hoá/hóa, thuỷ/thủy). Giữ nguyên độ dài chuỗi."""
    return _TONE_RE.sub(lambda m: _TONE[m.group(1)], unicodedata.normalize("NFC", s))


def _phrase_re(phrase):
    phrase = tone_norm(phrase)
    body = r".{1,40}?".join(_part_re(p) for p in phrase.split("..."))
    return re.compile(r"(?<!\w)" + body + r"(?!\w)", F)


def _anchor(phrase):
    """Đoạn chữ bắt buộc dài nhất của cụm (chữ thường, khoảng trắng gộp). Cụm không có neo trong văn bản thì khỏi chạy regex."""
    parts = re.split(r"\.\.\.|\[[^\]]*\]", tone_norm(phrase).lower())
    return max((" ".join(p.split()) for p in parts), key=len, default="")


_ENTRIES, _BY_LEN, _STRUCT, _LEAD = [], [], [], []


def reload():
    """Dựng lại từ điển (sau khi học thêm cụm mới)."""
    global _ENTRIES, _BY_LEN, _STRUCT, _LEAD
    _ENTRIES = []
    for e in L.entries():
        e["re"] = _phrase_re(e["phrase"])
        e["anchor"] = _anchor(e["phrase"])
        _ENTRIES.append(e)
    _BY_LEN = sorted(_ENTRIES, key=lambda e: -len(e["phrase"]))
    _STRUCT = [(re.compile(p, F), label, w) for p, label, w in L.STRUCT]
    _LEAD = [
        re.compile(r"(^|[.!?]\s+|\n)" + _phrase_re(e["phrase"]).pattern + r"\s*,?\s*", F)
        for e in _ENTRIES if e["delete"] and "..." not in e["phrase"]
    ]


reload()


def _tidy(text: str) -> str:
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r"^\s*[,;]\s*", "", text, flags=re.M)
    text = re.sub(r"(?<=[.!?])\s*,", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+\n", "\n", text)

    def cap(m):
        return m.group(1) + m.group(2).upper()
    text = re.sub(r"(^|[.!?]\s+|\n)([^\W\d_])", cap, text, flags=re.U)
    return text.strip()


_SPLIT = re.compile(r",\s+(nhưng|tuy nhiên|do đó|vì vậy)\s+", F)


def _cv(lens):
    m = sum(lens) / len(lens)
    return (sum((x - m) ** 2 for x in lens) / len(lens)) ** 0.5 / m if m else 0.0


_MERGE = re.compile(r"^(đồng thời|ngoài ra|bên cạnh đó)\s*,?\s+", F)


def _merge_short(text: str, max_len: int = 10) -> str:
    """Gộp hai câu cụt liền nhau khi câu sau mở bằng từ cộng thêm (đồng thời, ngoài ra, bên cạnh đó).
    Chỉ gộp khi cả hai dưới 11 từ và câu trước kết thúc bằng dấu chấm."""
    out = []
    for ln in text.split("\n"):
        ss = [s for s in re.split(r"(?<=[.!?])\s+", ln) if s]
        res = []
        for s in ss:
            m = _MERGE.match(s)
            if (m and res and res[-1].endswith(".") and len(res[-1].split()) <= max_len
                    and len(s.split()) <= max_len + 1 and "⟦" not in res[-1][-3:]):
                res[-1] = res[-1][:-1] + ", " + m.group(1).lower() + " " + s[m.end():]
            else:
                res.append(s)
        out.append(" ".join(res))
    return "\n".join(out)


def _vary_rhythm(text: str, min_len: int = 20, target: float = 0.45) -> str:
    """Khi các câu dài đều nhau: tách câu dài ở chỗ chuyển ý (nhưng, tuy nhiên, do đó, vì vậy) để có câu ngắn xen câu dài.
    Chỉ tách, không gộp và không đổi chữ nào ngoài việc viết hoa từ nối, nên nghĩa giữ nguyên."""
    parts = []  # (đoạn, là_câu)
    for ln in text.split("\n"):
        parts.append([s for s in re.split(r"(?<=[.!?])\s+", ln) if s])
    flat = [s for ln in parts for s in ln]
    if len(flat) < 5:
        return text
    lens = [len(s.split()) for s in flat]
    if _cv(lens) >= target:
        return text
    for _ in range(len(flat)):
        best = None
        for li, ln in enumerate(parts):
            for si, s in enumerate(ln):
                n = len(s.split())
                if n < min_len:
                    continue
                for m in _SPLIT.finditer(s):
                    a, b = s[:m.start()], s[m.end():]
                    na, nb = len(a.split()), len(b.split())
                    if min(na, nb) < 5:
                        continue
                    # ưu tiên chỗ tách cho ra câu ngắn nhất rõ rệt (lệch xa giữa câu)
                    score = abs(na - nb)
                    if best is None or score > best[0]:
                        best = (score, li, si, m, a, b)
        if best is None:
            break
        _, li, si, m, a, b = best
        w = m.group(1)
        first = a.rstrip(" ,;") + "."
        second = w[:1].upper() + w[1:] + " " + b
        parts[li][si:si + 1] = [first, second]
        lens = [len(s.split()) for ln in parts for s in ln]
        if _cv(lens) >= target:
            break
    return "\n".join(" ".join(ln) for ln in parts)


def humanize(text: str, register: str = "chung") -> str:
    if register == "hoc-thuat":
        text = re.sub(r'"([^"\n]+)"', "“\\1”", text)
    text, store = protect(text)
    for p in DELETE_SENTENCE:
        text = re.sub(r"\s*" + p, "", text, flags=F)
    for rx in _LEAD:
        text = rx.sub(lambda m: m.group(1), text)
    for p in DELETE:
        text = re.sub(p + r"\s*", "", text, flags=F)
    for p, r in REPLACE:
        text = re.sub(p, r, text, flags=F)
    if register == "hoc-thuat":
        text = re.sub(r"\s*;\s*", ", ", text)
        text = re.sub(r"\bbạn\b", "người đọc", text, flags=F)
    text = _merge_short(_tidy(text))
    if M.get(register)["tach_cau"]:
        text = _vary_rhythm(text)
    return restore(_tidy(text), store)


# ---------- chấm điểm ----------
_PART = re.compile(r"(?<!\w)(nhé|đấy|cơ|nhỉ|ạ|nghe|nha|nhá|hả)\s*(?:[.!?…,]|$)", F | re.M)
_COL = re.compile(r"(?<!\w)(thế là|cơ mà|mà thôi|thôi thì|thật ra|tiện thể|kiểu như|rồi là|à mà|nói chung|chắc là|hình như|chả|chẳng|mình thấy)(?!\w)", F)

def _sentences(text):
    return [s.strip() for s in re.split(r"[.!?\n]+", text) if s.strip()]


# Đo trên 191 bài người và 475 bài AI (tools/calibrate.py): các dấu hiệu này gặp ở văn người nhiều hơn văn AI,
# nên ở chế độ chung, email, mxh... chỉ nhắc chứ không cộng điểm. Văn học thuật, hành chính vẫn tính vì là lỗi văn phong.
_CONN_OPEN = re.compile(r"\s*(tuy nhiên|ngoài ra|bên cạnh đó|hơn nữa|đặc biệt|trong khi đó|đồng thời|do đó|vì vậy|"
                        r"nhìn chung|tóm lại|thêm vào đó|không những thế|qua đó|từ đó|nhờ đó|cuối cùng)(?!\w)", F)
REPORT_ONLY = {"gọi người đọc là 'bạn' (văn học thuật/báo cáo nên bỏ)", "dấu chấm phẩy trong văn xuôi", "emoji",
               "câu bị động kiểu dịch ('được ... bởi')"}


def analyze(text: str, register: str = "chung") -> dict:
    mode = M.get(register)
    text = unicodedata.normalize("NFC", text)
    prot, store = protect(text)
    prot = tone_norm(prot)
    words = max(len(prot.split()), 1)
    hits, points = [], 0

    # 1) cụm từ điển: dài trước, che đoạn đã khớp để không tính trùng
    masked = prot
    found = {}
    low_all = " ".join(prot.lower().split())
    for e in _BY_LEN:
        if e["anchor"] not in low_all:
            continue
        ms = list(e["re"].finditer(masked))
        if not ms:
            continue
        masked = e["re"].sub(lambda m: " " * len(m.group(0)), masked)
        found[e["phrase"]] = (e, len(ms))
    # mức 1 chỉ tính khi lặp từ 2 lần, hoặc khi dồn từ 3 cụm mức 1 khác nhau trở lên trong bài (dồn cụm khuôn mẫu)
    lv1_cluster = sum(1 for e, n in found.values() if e["level"] == 1) >= 3
    for phrase, (e, n) in found.items():
        lv = e["level"]
        if lv == 1:
            if n < 2 and not lv1_cluster:
                continue
            pts = n * L.POINTS[1] * (2 if lv1_cluster else 1)
        else:
            pts = n * L.POINTS[lv]
        pts *= mode["nhom"].get(e["cat"], 1.0)
        points += pts
        hits.append({"loai": "cụm", "muc": lv, "nhom": e["cat"], "noi_dung": phrase, "so_lan": n,
                     "goi_y": e.get("hint") or L.GOI_Y.get(e["cat"], "")})
    # cụm mức >=2 lặp lại nhiều lần
    for phrase, (e, n) in found.items():
        if e["level"] >= 2 and n >= 2:
            points += 3
            hits.append({"loai": "lặp", "muc": e["level"], "nhom": "lặp cụm",
                         "noi_dung": f"cụm '{phrase}' xuất hiện {n} lần", "so_lan": n,
                         "goi_y": "Chỉ giữ một lần, các lần sau nói bằng ý cụ thể."})

    # 2) mẫu cấu trúc (nhóm 8)
    for rx, label, w in _STRUCT:
        n = len(rx.findall(masked))
        if n:
            points += n * w
            hits.append({"loai": "cấu trúc", "muc": 3, "nhom": "cấu trúc câu", "noi_dung": label,
                         "so_lan": n, "goi_y": "Giữ tối đa một lần, nói thẳng ý chính."})

    # 3) lỗi định dạng và văn dịch
    for p, label in DETECT:
        n = len(re.findall(p, masked, flags=F))
        if n:
            only_note = label in REPORT_ONLY and register not in ("hoc-thuat", "hanh-chinh")
            if not only_note:
                points += n
            hits.append({"loai": "hình thức", "muc": 1, "nhom": "văn dịch/định dạng",
                         "noi_dung": label + (" (chỉ nhắc, không tính điểm)" if only_note else ""), "so_lan": n, "goi_y": ""})

    # 4) nhóm 9: mật độ tính từ, danh từ trừu tượng
    low = masked.lower()
    adj_counts = Counter()
    for grp, ws in L.ADJ.items():
        for w in ws:
            n = len(re.findall(r"(?<!\w)" + re.escape(w) + r"(?!\w)", low))
            if n:
                adj_counts[w] = n
    dens = sum(adj_counts.values()) / words * 100
    if dens > 3 and sum(adj_counts.values()) >= 3:
        points += 4
        top = ", ".join(f"{w} x{n}" for w, n in adj_counts.most_common(5))
        hits.append({"loai": "mật độ", "muc": 2, "nhom": "tính từ/danh từ trừu tượng",
                     "noi_dung": f"{dens:.1f} từ/100 từ ({top})", "so_lan": sum(adj_counts.values()),
                     "goi_y": "Thay bằng số liệu hoặc việc cụ thể."})

    # 5) heuristic nhóm 12
    sents = _sentences(prot)
    lens = [len(s.split()) for s in sents]
    longs = [s for s in sents if len(s.split()) > 35 and not re.search(r"\d|⟦", s)]
    if longs:
        points += 2 * len(longs)
        hits.append({"loai": "heuristic", "muc": 2, "nhom": "câu dài ít thông tin",
                     "noi_dung": f"{len(longs)} câu >35 từ không có số liệu/nguồn", "so_lan": len(longs),
                     "goi_y": "Tách câu hoặc bổ sung dữ kiện cụ thể."})
    rhythm = 0.0
    cv = None
    if len(lens) >= 5:
        mean = sum(lens) / len(lens)
        sd = (sum((x - mean) ** 2 for x in lens) / len(lens)) ** 0.5
        cv = sd / mean if mean else 0.0
        rhythm = max(0.0, 0.5 - cv) * 40 * mode["nhip"]  # điểm trên 100 từ: câu càng đều nhịp càng cao
        if rhythm >= 2:
            hits.append({"loai": "nhịp", "muc": 2, "nhom": "nhịp câu đều",
                         "noi_dung": f"độ dài câu ít biến thiên (hệ số {cv:.2f}; văn người thường từ 0,45 trở lên)",
                         "so_lan": 1, "goi_y": "Xen câu rất ngắn (dưới 7 từ) với câu dài (trên 25 từ). Tách câu dài ở chỗ chuyển ý (nhưng, tuy nhiên, do đó), gộp hai câu cụt. Câu dài nhất: "
                         + str(sorted(lens, reverse=True)[:3]) + " từ; ngắn nhất: " + str(sorted(lens)[:3]) + " từ."})
        starts = Counter(" ".join(s.lower().split()[:2]) for s in sents)
        top_start, top_n = starts.most_common(1)[0]
        if top_n >= 3:
            # chỉ nhắc: đo thấy gặp ở văn người (24%) nhiều hơn văn AI (10%)
            hits.append({"loai": "heuristic", "muc": 2, "nhom": "cấu trúc quá cân xứng",
                         "noi_dung": f"{top_n} câu cùng mở bằng '{top_start}'", "so_lan": 1,
                         "goi_y": "Đổi cách mở câu."})
    if len(lens) >= 4:
        last = set(w for w in re.findall(r"\w+", sents[-1].lower()) if len(w) > 3)
        if last:
            best = max((len(last & set(w for w in re.findall(r"\w+", s.lower()) if len(w) > 3))
                        / len(last | set(w for w in re.findall(r"\w+", s.lower()) if len(w) > 3))
                        for s in sents[:-1]), default=0)
            if best >= 0.5:
                points += 3
                hits.append({"loai": "heuristic", "muc": 2, "nhom": "kết luận lặp lại",
                             "noi_dung": "câu cuối trùng ý với câu phía trên", "so_lan": 1,
                             "goi_y": "Bỏ câu kết hoặc thay bằng ý mới/việc cần làm."})
    triples = len(re.findall(
        r"(?<!\w)[^\W\d_]+(?:\s[^\W\d_]+){0,2},\s+[^\W\d_]+(?:\s[^\W\d_]+){0,2}\s+và\s+[^\W\d_]+", prot))
    if triples >= 3 and triples / max(len(sents), 1) >= 0.3:
        points += 3
        hits.append({"loai": "heuristic", "muc": 2, "nhom": "quy tắc bộ ba",
                     "noi_dung": f"{triples} chuỗi liệt kê đúng 3 vế (A, B và C)", "so_lan": triples,
                     "goi_y": "Liệt kê đúng số ý có thật: hai hoặc bốn cũng được, đừng cố cho đủ ba."})
    opens = [s for s in sents if _CONN_OPEN.match(s)]
    if len(opens) >= 3 and len(opens) / max(len(sents), 1) >= 0.25:
        points += 2 * len(opens)
        hits.append({"loai": "heuristic", "muc": 2, "nhom": "từ nối đầu câu dày",
                     "noi_dung": f"{len(opens)}/{len(sents)} câu mở bằng từ nối (" + ", ".join(sorted({_CONN_OPEN.match(s).group(1).lower() for s in opens})) + ")",
                     "so_lan": len(opens), "goi_y": "Bỏ bớt từ nối đầu câu; để câu sau nối ý bằng nội dung hoặc lặp từ khoá của câu trước."})
    colons = prot.count(":")
    if colons >= 3 and colons / max(len(sents), 1) >= 0.3:
        # chỉ nhắc: đo thấy không phân biệt được văn AI
        hits.append({"loai": "heuristic", "muc": 1, "nhom": "lạm dụng dấu hai chấm",
                     "noi_dung": f"{colons} dấu ':' trong {len(sents)} câu", "so_lan": colons,
                     "goi_y": "Chuyển thành câu liền mạch thay vì kiểu tiêu đề: giải thích."})
    ung = [s for s in sents if re.search(
        r"(?<!\w)(đáng kể|khả quan|tích cực|nổi bật|vượt trội|thiết thực|thành công|hiệu quả)(?!\w)", s, F)
        and not re.search(r"\d|⟦", s)]
    if len(ung) >= 2:
        points += 2 * len(ung)
        hits.append({"loai": "heuristic", "muc": 2, "nhom": "nhận xét thiếu căn cứ",
                     "noi_dung": f"{len(ung)} câu đánh giá không kèm số liệu/nguồn", "so_lan": len(ung),
                     "goi_y": "Thêm số liệu, nguồn hoặc bỏ lời đánh giá."})

    # tín hiệu người: trợ từ cuối câu, từ nối khẩu ngữ, câu rất ngắn (chỉ trừ điểm nhẹ, tối đa 8 điểm/100 từ)
    n_part = len(_PART.findall(prot))
    n_col = len(_COL.findall(prot))
    short = sum(1 for x in lens if x <= 6) / max(len(lens), 1)
    human = min(8.0, 2 * (n_part + n_col) / words * 100 + 20 * max(0.0, short - 0.05))
    if human >= 1:
        hits.append({"loai": "người", "muc": 0, "nhom": "tín hiệu người",
                     "noi_dung": f"{n_part} trợ từ cuối câu, {n_col} từ nối khẩu ngữ, {short:.0%} câu rất ngắn (trừ {human:.1f} điểm/100 từ)",
                     "so_lan": n_part + n_col, "goi_y": ""})
    density = max(0.0, points / words * 100 + rhythm - human)  # điểm trọng số trên 100 từ
    score = round(100 * (1 - math.exp(-density / 40)))  # bão hoà dần, không chạm trần 100 quá sớm
    hits.sort(key=lambda h: (-h["muc"], -h["so_lan"]))
    points = round(points, 1)
    if points == int(points):
        points = int(points)
    return {"words": words, "score": score, "points": points, "register": register, "nhip": round(rhythm, 1),
            "cv": None if cv is None else round(cv, 2), "diem_nguoi": round(human, 1), "hits": hits}
