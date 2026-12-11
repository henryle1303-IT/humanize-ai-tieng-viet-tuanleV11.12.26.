"""Hồ sơ giọng riêng: học từ vài bài người dùng tự viết, rồi so một văn bản với giọng đó.

Chỉ đo thói quen bề mặt (độ dài câu, cách xưng hô, trợ từ, từ nối, dấu câu, cách mở câu).
Dùng để gợi ý sửa cho giống giọng người viết, không dùng để xác định ai viết.
"""
import json, os, re
from collections import Counter

PROFILE_PATH = os.environ.get("HUMANIZE_VIET_PROFILE",
                              os.path.join(os.path.expanduser("~"), ".humanize_viet", "profile.json"))
F = re.I
PRONOUNS = ["tôi", "mình", "chúng tôi", "chúng mình", "chúng ta", "em", "anh", "chị", "tớ", "tui", "bọn mình", "ta"]
PARTICLES = ["nhé", "nha", "ạ", "nhỉ", "đấy", "đó", "cơ", "mà", "thôi", "luôn", "hả", "á"]
CONNECTIVES = ["nhưng", "vì", "nên", "thì", "mà", "còn", "nếu", "tuy nhiên", "do đó", "vì vậy", "ngoài ra",
               "bên cạnh đó", "đồng thời", "thế là", "rồi", "cho nên", "thật ra", "nói chung", "cơ mà"]


def _sents(t):
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", t) if len(s.split()) >= 1 and s.strip()]


def _count(words_text, items):
    out = {}
    for it in items:
        n = len(re.findall(r"(?<!\w)" + re.escape(it) + r"(?!\w)", words_text, F))
        if n:
            out[it] = n
    return out


def features(texts):
    if isinstance(texts, str):
        texts = [texts]
    allt = "\n".join(texts)
    sents = [s for t in texts for s in _sents(t)]
    lens = [len(s.split()) for s in sents] or [0]
    words = max(sum(len(t.split()) for t in texts), 1)
    mean = sum(lens) / len(lens)
    sd = (sum((x - mean) ** 2 for x in lens) / len(lens)) ** 0.5
    per100 = lambda n: round(n / words * 100, 2)
    starts = Counter(" ".join(s.lower().split()[:1]) for s in sents)
    end_part = Counter()
    for s in sents:
        m = re.search(r"(\w+)\s*[.!?…]*$", s)
        if m and m.group(1).lower() in PARTICLES:
            end_part[m.group(1).lower()] += 1
    return {
        "so_bai": len(texts), "so_tu": words, "so_cau": len(sents),
        "do_dai_cau_tb": round(mean, 1), "he_so_bien_thien": round(sd / mean, 2) if mean else 0,
        "ty_le_cau_ngan": round(sum(1 for x in lens if x <= 6) / len(lens), 2),
        "ty_le_cau_dai": round(sum(1 for x in lens if x >= 30) / len(lens), 2),
        "xung_ho": {k: per100(v) for k, v in _count(allt, PRONOUNS).items()},
        "tro_tu_cuoi_cau": {k: round(v / len(sents), 2) for k, v in end_part.items()},
        "tu_noi": {k: per100(v) for k, v in _count(allt, CONNECTIVES).items()},
        "dau_phay_moi_cau": round(allt.count(",") / len(sents), 2),
        "dau_cham_phay": per100(allt.count(";")), "dau_hai_cham": per100(allt.count(":")),
        "cham_than": per100(allt.count("!")), "cham_hoi": per100(allt.count("?")),
        "mo_cau_hay_dung": [w for w, n in starts.most_common(8) if n >= 2],
    }


def learn(texts, path=None):
    prof = features(texts)
    path = path or PROFILE_PATH
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    json.dump(prof, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return prof, path


def load(path=None):
    path = path or PROFILE_PATH
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def compare(text, prof):
    """Trả về danh sách gợi ý: chỗ văn bản lệch khỏi giọng trong hồ sơ."""
    f = features(text)
    tips = []
    if prof["do_dai_cau_tb"] and abs(f["do_dai_cau_tb"] - prof["do_dai_cau_tb"]) / prof["do_dai_cau_tb"] > 0.3:
        tips.append(f"Câu trung bình {f['do_dai_cau_tb']} từ, bạn thường viết {prof['do_dai_cau_tb']} từ."
                    + (" Tách bớt câu dài." if f["do_dai_cau_tb"] > prof["do_dai_cau_tb"] else " Gộp bớt câu cụt."))
    if f["so_cau"] >= 5 and f["he_so_bien_thien"] < prof["he_so_bien_thien"] - 0.15:
        tips.append(f"Nhịp câu đều hơn giọng bạn (hệ số {f['he_so_bien_thien']}, bạn thường {prof['he_so_bien_thien']}). Xen thêm câu ngắn.")
    if prof["ty_le_cau_ngan"] >= 0.1 and f["so_cau"] >= 5 and f["ty_le_cau_ngan"] < prof["ty_le_cau_ngan"] / 2:
        tips.append(f"Bạn hay dùng câu rất ngắn ({prof['ty_le_cau_ngan']:.0%} số câu), bài này chỉ {f['ty_le_cau_ngan']:.0%}.")
    pf, tf = prof["xung_ho"], f["xung_ho"]
    if pf and tf:
        top_p = max(pf, key=pf.get); top_t = max(tf, key=tf.get)
        if top_p != top_t:
            tips.append(f"Bài xưng '{top_t}', bạn thường xưng '{top_p}'.")
    for k in ("dau_cham_phay", "dau_hai_cham", "cham_than"):
        if f[k] > max(prof[k] * 3, 0.5):
            name = {"dau_cham_phay": "dấu chấm phẩy", "dau_hai_cham": "dấu hai chấm", "cham_than": "dấu chấm than"}[k]
            tips.append(f"Dùng {name} nhiều hơn hẳn thói quen của bạn ({f[k]} so với {prof[k]} trên 100 từ).")
    for w, v in f["tu_noi"].items():
        if v >= 0.8 and prof["tu_noi"].get(w, 0) < v / 4:
            tips.append(f"Từ nối '{w}' dày ({v}/100 từ) mà bạn ít dùng. Đổi sang cách nối quen của bạn: "
                        + ", ".join(sorted(prof["tu_noi"], key=prof["tu_noi"].get, reverse=True)[:4]) + ".")
    if prof["tro_tu_cuoi_cau"] and not f["tro_tu_cuoi_cau"] and f["so_cau"] >= 4:
        tips.append("Bạn hay kết câu bằng " + ", ".join(f"'{k}'" for k in prof["tro_tu_cuoi_cau"]) + "; bài này không có. Chỉ thêm nếu hợp thể loại.")
    return tips


def summary(prof):
    xh = ", ".join(f"{k} ({v})" for k, v in sorted(prof["xung_ho"].items(), key=lambda kv: -kv[1])[:3]) or "không rõ"
    tn = ", ".join(sorted(prof["tu_noi"], key=prof["tu_noi"].get, reverse=True)[:5]) or "không rõ"
    tt = ", ".join(prof["tro_tu_cuoi_cau"]) or "ít dùng"
    return (f"Giọng học từ {prof['so_bai']} bài, {prof['so_tu']} từ. Câu trung bình {prof['do_dai_cau_tb']} từ, "
            f"hệ số biến thiên {prof['he_so_bien_thien']}, {prof['ty_le_cau_ngan']:.0%} câu rất ngắn, {prof['ty_le_cau_dai']:.0%} câu từ 30 từ. "
            f"Xưng hô: {xh}. Từ nối hay dùng: {tn}. Trợ từ cuối câu: {tt}. "
            f"Dấu phẩy {prof['dau_phay_moi_cau']}/câu; chấm than {prof['cham_than']}, hai chấm {prof['dau_hai_cham']}, chấm phẩy {prof['dau_cham_phay']} trên 100 từ.")
