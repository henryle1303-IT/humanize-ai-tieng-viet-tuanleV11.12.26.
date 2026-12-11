"""Nhập cụm AI từ các repo cộng đồng đã clone về (chỉ đọc như dữ liệu, không chạy mã) vào humanize_viet/lexicon_repo.txt.

Dùng: python tools/import_repos.py THƯ_MỤC_CHỨA_CÁC_REPO [--human DIR ...] [--dry-run]
Thư mục chứa các repo có tên: huuan26_vn-avoid-ai-writing, torintran_thoi-hon-van.
Chỉ lấy cụm trong mảng/quy tắc "dấu hiệu AI" của hai repo này. Hai repo vina-me và viet-tu-nhien chỉ có bảng trộn lẫn ví dụ tốt và xấu nên không lấy tự động.
Quy tắc: bỏ trùng và cụm thừa với từ điển gốc và file Excel; cụm từ 2 âm tiết trở xuống không nhập;
cụm có trong >= 2 bài người viết bị loại, trong 1 bài thì hạ mức 1.
"""
import argparse, collections, glob, os, re, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from humanize_viet import lexicon as L
from humanize_viet.core import _phrase_re, tone_norm

nf = lambda s: unicodedata.normalize("NFC", s).strip().strip(".,;:!?…\"“”'").strip()
syl = lambda s: len(re.findall(r"\w+", s))
norm = lambda s: " ".join(re.findall(r"\w+|\.\.\.", tone_norm(s).lower()))
contains = lambda big, small: re.search(r"(?<!\w)" + re.escape(small) + r"(?!\w)", big)
CAT = "dấu hiệu AI bổ sung (repo cộng đồng)"
HINT = "Viết lại bằng điều cụ thể: nêu việc, số liệu, tên riêng. Bỏ cụm sáo hoặc đổi sang cách nói thường."
LEVEL = {"TIER1A_PHRASES": 3, "ai_vocab": 3, "chatbot_leftover": 3, "ai_cadence": 2,
         "translationese": 2, "TIER1B_CLARITY": 2, "TIER3_PHRASES": 2, "TIER2_WORDS": 1, "TIER3_WORDS": 1}


def collect(base):
    cands = {}

    def add(p, src, grp, lv):
        p = nf(p)
        n = syl(p)
        if n < 3 or n > 12 or re.search(r"[\\\[\]{}()|^$*+?<>=/@#_→]", p): return
        if n == 3: lv = min(lv, 1)  # cụm 3 âm tiết quá phổ thông: chỉ tính khi lặp
        cands.setdefault(p.lower(), {"phrase": p, "src": src, "level": lv})

    p = os.path.join(base, "huuan26_vn-avoid-ai-writing/detector/patterns-vi.js")
    if os.path.exists(p):
        js = open(p, encoding="utf-8").read()
        for m in re.finditer(r"const\s+([A-Z0-9_]+)\s*=\s*\[(.*?)\];", js, re.S):
            lv = LEVEL.get(m.group(1))
            if lv is None: continue
            for s in re.findall(r'"([^"\n]{4,80})"', m.group(2)):
                if re.search(r"[a-zà-ỹ]", s): add(s, "vn-avoid-ai-writing", m.group(1), lv)
    p = os.path.join(base, "torintran_thoi-hon-van/src/thoi_hon_van/patterns.py")
    if os.path.exists(p):
        py = open(p, encoding="utf-8").read()
        for m in re.finditer(r'category="(\w+)".*?pattern=r"(.*?)",\s*\n\s*message', py, re.S):
            cat, pat = m.groups()
            if cat not in LEVEL: continue
            for alt in re.findall(r"\(\?:([^()]+)\)", pat):
                for a in alt.split("|"):
                    if re.fullmatch(r"[\w\sÀ-ỹ]+", a.strip()): add(a, "thoi-hon-van", cat, LEVEL[cat])
    # mahiepit/ChuotVan: luật re: S('a|b')/W('a|b') kèm level 1-3
    p = os.path.join(base, "mahiepit_ChuotVan/skills/chuot-van/scripts/rules.mjs")
    if os.path.exists(p):
        js = open(p, encoding="utf-8").read()
        for m in re.finditer(r"group:\s*'([\w-]+)',\s*level:\s*(\d)\s*,\s*re:\s*[SW]\('([^']+)'\)", js):
            grp, lv, pat = m.group(1), int(m.group(2)), m.group(3)
            if grp in ("dinh-dang", "nhip-van"): continue
            depth, cur, alts = 0, "", []
            for ch in pat:
                if ch == "(": depth += 1
                if ch == ")": depth -= 1
                if ch == "|" and depth == 0: alts.append(cur); cur = ""
                else: cur += ch
            alts.append(cur)
            for a in alts:
                if re.fullmatch(r"[\w\s,À-ỹ]+", a.strip()): add(a, "ChuotVan", grp, lv)
    # dannybosie/slop-lint: phrases: [...] trong rules/vi.ts
    p = os.path.join(base, "dannybosie_slop-lint/rules/vi.ts")
    if os.path.exists(p):
        ts = open(p, encoding="utf-8").read()
        for m in re.finditer(r'severity:\s*"(\w+)".*?phrases:\s*\[(.*?)\]', ts, re.S):
            lv = {"error": 3, "warning": 2, "info": 1}.get(m.group(1), 1)
            for s in re.findall(r'"([^"\n]{4,80})"', m.group(2)): add(s, "slop-lint", m.group(1), lv)
    return cands


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="+", help="Một hoặc nhiều thư mục chứa repo đã clone")
    ap.add_argument("--human", nargs="*", default=[])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    human = []
    for d in a.human:
        for f in glob.glob(os.path.join(d, "**", "*.*"), recursive=True):
            if f.endswith((".txt", ".md")): human.append(open(f, encoding="utf-8", errors="ignore").read())
    pool = [{"phrase": e["phrase"], "level": e["level"]} for e in L._parse(L.TEXT)[0] + L._ext()[0]]
    seen = {norm(e["phrase"]) for e in pool}
    allc = {}
    for b in a.base:
        for k, v in collect(b).items(): allc.setdefault(k, v)
    cands = sorted(allc.values(), key=lambda r: (-r["level"], len(r["phrase"])))
    stat, kept = collections.Counter(), []
    for r in cands:
        ph = r["phrase"]; n = norm(ph)
        if n in seen: stat["bỏ: trùng hệt"] += 1; continue
        bad = None
        for e in pool:
            en = norm(e["phrase"])
            if "..." in e["phrase"] or "[" in e["phrase"]: continue
            if contains(n, en) and r["level"] <= e["level"]: bad = "chứa cụm ngắn đã có"; break
            if "..." not in ph and contains(en, n) and e["level"] <= r["level"]: bad = "làm cụm đã có thành thừa"; break
        if bad: stat["bỏ: " + bad] += 1; continue
        if human:
            rx = _phrase_re(ph)
            nh = sum(1 for t in human if rx.search(t))
            if nh >= 2: stat["bỏ: có trong >=2 bài người viết"] += 1; continue
            if nh == 1: r["level"] = 1; stat["hạ mức 1: có trong 1 bài người viết"] += 1
        seen.add(n); pool.append({"phrase": ph, "level": r["level"]}); kept.append(r)
    by = collections.Counter(r["level"] for r in kept)
    print("Kết quả:", dict(stat), "| nhập", len(kept), "| theo mức", dict(sorted(by.items(), reverse=True)))
    print("Nguồn:", dict(collections.Counter(r["src"] for r in kept)))
    if not a.dry_run:
        lines = ["# Sinh bởi tools/import_repos.py từ repo cộng đồng (xem CREDITS.md). Định dạng: mức|cụm|cờ|gợi ý.", "",
                 "@" + CAT + "|" + HINT, "# " + CAT]
        lines += [f"{r['level']}|{r['phrase'][:1].upper() + r['phrase'][1:]}||" for r in kept]
        open(os.path.join(ROOT, "humanize_viet", "lexicon_repo.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print("Đã ghi humanize_viet/lexicon_repo.txt")


if __name__ == "__main__":
    main()
