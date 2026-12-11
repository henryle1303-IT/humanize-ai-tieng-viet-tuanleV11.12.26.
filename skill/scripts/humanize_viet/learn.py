"""Tự học cụm AI mới từ văn bản AI, loại cụm phổ biến ở văn người viết."""
import datetime, re
from collections import Counter, defaultdict
from . import lexicon as L
from . import core

# từ chức năng: cụm không được mở đầu hoặc kết thúc bằng các từ này
STOP = set("""và của là có cho các những một trong để với được này đó khi từ đã sẽ cũng như nhưng thì mà bởi về ra vào
lên tại theo hay hoặc nên rất đang còn vì nếu do đến người việc sự cả mỗi mọi nó họ chúng tôi ta bạn anh chị em
đây kia nào gì sao đâu thế vậy lại nữa vẫn chỉ cùng đều bị hơn nhất quá lắm thật""".split())
TOKEN = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*", re.U)
CLAUSE = re.compile(r"[.!?\n;:,()“”\"\[\]⟦⟧]|\d+")


def _ngrams(text, nmin=3, nmax=12):
    """Trả về set cụm (chữ thường) trong một văn bản, bỏ tên riêng giữa câu."""
    prot, _ = core.protect(text)
    out = set()
    for clause in CLAUSE.split(prot):
        toks = TOKEN.findall(clause)
        if len(toks) < nmin:
            continue
        for i in range(len(toks)):
            for n in range(nmin, nmax + 1):
                g = toks[i:i + n]
                if len(g) < n:
                    break
                # token viết hoa giữa cụm (trừ token đầu) là tên riêng
                if any(t[0].isupper() for t in g[1:]) or (i > 0 and g[0][0].isupper()):
                    continue
                low = [t.lower() for t in g]
                if low[0] in STOP or low[-1] in STOP:
                    continue
                if sum(t in STOP for t in low) > n // 2:
                    continue
                out.add(" ".join(low))
    return out


def _covered(phrase):
    return any(e["re"].search(phrase) for e in core._ENTRIES)


def learn(ai_texts, human_texts=(), min_docs=2, max_new=200):
    """Học từ danh sách văn bản AI. Trả về (cụm mới, tổng số cụm đã học)."""
    docs = [_ngrams(t) for t in ai_texts]
    cnt = Counter(g for d in docs for g in d)
    base = [_ngrams(t) for t in human_texts]
    base_cnt = Counter(g for d in base for g in d)
    base_cut = max(1, int(0.05 * len(base))) if base else 0
    cand = {}
    for g, n in cnt.items():
        if n < min_docs:
            continue
        if base and base_cnt.get(g, 0) >= base_cut:
            continue
        cand[g] = n
    # giữ cụm tối đại: bỏ cụm con nếu cụm dài hơn có cùng số văn bản
    keep = {}
    for g, n in sorted(cand.items(), key=lambda kv: -len(kv[0])):
        if any(g != h and g in h and cand[h] == n for h in keep):
            continue
        keep[g] = n
    data = L.load_learned()
    added = []
    today = datetime.date.today().isoformat()
    for g, n in sorted(keep.items(), key=lambda kv: (-kv[1], kv[0]))[:max_new]:
        if g in data["ignore"] or _covered(g):
            continue
        info = data["phrases"].get(g)
        if info is None:
            data["phrases"][g] = {"docs": n, "added": today}
            added.append(g)
        else:
            info["docs"] = info.get("docs", 0) + n
    L.save_learned(data)
    core.reload()
    return added, len(data["phrases"])


def forget(phrase):
    data = L.load_learned()
    phrase = phrase.lower().strip()
    data["phrases"].pop(phrase, None)
    if phrase not in data["ignore"]:
        data["ignore"].append(phrase)
    L.save_learned(data)
    core.reload()
