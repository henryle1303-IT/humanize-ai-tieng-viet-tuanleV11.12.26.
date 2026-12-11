"""Nhập từ điển cụm AI từ các file Excel vào humanize_viet/lexicon_ext.txt (có kiểm soát).

Dùng:
  python tools/import_xlsx.py FILE1.xlsx FILE2.xlsx [--human DIR ...] [--ai DIR ...] [--dry-run]

Hai định dạng được nhận (tự nhận theo tiêu đề cột):
  - "Cụm từ" + "Điểm gợi ý (0–10)" + "Nhóm dấu hiệu" + "Hướng xử lý" (+ "Cách biên soạn")
  - "Từ / Cụm từ mang dấu AI" + "Mức độ AI" + "Nhóm chủ đề" + "Cách thay thế tự nhiên" (+ "Ghi chú biên tập")

Quy tắc kiểm soát:
  1. Chuẩn hoá NFC, chữ thường, bỏ dấu câu cuối. Bỏ trùng với từ điển hiện có và giữa các file.
  2. Từ 1 đến 2 âm tiết: không làm cụm, chuyển sang danh sách theo dõi tần suất (nhóm tính từ).
  3. Mức: Rất cao -> 4 (từ 4 âm tiết) hoặc 3; Cao -> 3; Trung bình -> 2.
     Điểm 0-10: 7+ -> 3; 5-6 -> 2; 3-4 -> 1; "biến thể có kiểm soát" không quá mức 2.
  3b. Nhóm chuyên ngành (kinh doanh, học thuật, công nghệ): mức tối đa 2, "Trung bình" chỉ còn mức 1
      vì nhiều cụm trong đó là thuật ngữ đúng (ví dụ "tối ưu hóa chuỗi cung ứng").
  4. Cụm nằm trong cụm khác cùng mức hoặc thấp hơn thì bỏ cụm dài (tránh thừa).
  5. Với --human: cụm xuất hiện trong từ 2 bài người viết trở lên bị loại; trong 1 bài thì hạ xuống mức 1.
"""
import argparse, collections, glob, os, re, sys, unicodedata

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
import openpyxl
from humanize_viet import lexicon as L
from humanize_viet.core import _phrase_re

nf = lambda s: unicodedata.normalize("NFC", str(s)).strip()
norm = lambda s: " ".join(re.findall(r"\w+|\.\.\.", s.lower()))
syl = lambda s: len(re.findall(r"\w+", s))
contains = lambda big, small: "..." not in small and re.search(r"(?<!\w)" + re.escape(small) + r"(?!\w)", big)


DOMAIN = {"kinh doanh & quản trị", "học thuật & giáo dục", "công nghệ & chuyển đổi số"}


def clean(p):
    p = nf(p).replace("…", "...")
    p = re.sub(r"\s+", " ", p).strip().strip(".,;:").strip()
    return p[:1].upper() + p[1:] if p else p


def read(path):
    ws = None
    wb = openpyxl.load_workbook(path, data_only=True)
    for w in wb.worksheets:
        head = [nf(c) if c else "" for c in next(w.iter_rows(max_row=1, values_only=True))]
        if "Cụm từ" in head or "Từ / Cụm từ mang dấu AI" in head:
            ws, hdr = w, head
            break
    if ws is None:
        raise SystemExit(f"Không nhận ra định dạng: {path}")
    out = []
    for r in list(ws.iter_rows(values_only=True))[1:]:
        d = dict(zip(hdr, r))
        if "Cụm từ" in d:
            ph = d.get("Cụm từ")
            if not ph: continue
            sc = int(d.get("Điểm gợi ý (0–10)") or 0)
            lv = 3 if sc >= 7 else 2 if sc >= 5 else 1 if sc >= 3 else 0
            if "kiểm soát" in nf(d.get("Cách biên soạn") or ""):
                lv = min(lv, 2)
            out.append({"src": "f1", "phrase": clean(ph), "level": lv, "freq": sc <= 1 or "tần suất" in nf(d.get("Nhóm dấu hiệu") or ""),
                        "cat": nf(d.get("Nhóm dấu hiệu") or "").lower(), "hint": nf(d.get("Hướng xử lý") or ""), "cat_hint": True})
        else:
            ph = d.get("Từ / Cụm từ mang dấu AI")
            if not ph: continue
            lv0 = {"Rất cao": 4, "Cao": 3, "Trung bình": 2}.get(nf(d.get("Mức độ AI") or ""), 2)
            cat = re.sub(r"^\d+\.\s*", "", nf(d.get("Nhóm chủ đề") or "")).lower()
            rep = nf(d.get("Cách thay thế tự nhiên") or ""); note = nf(d.get("Ghi chú biên tập") or "")
            hint = ("Thay bằng: " + rep if rep else "") + (". " + note if note else "")
            if cat in DOMAIN:
                lv0 = 1 if lv0 == 2 else min(lv0, 2)
            out.append({"src": "f2", "phrase": clean(ph), "level": lv0, "freq": False, "cat": cat, "hint": hint, "cat_hint": False})
    return out


def load_docs(dirs):
    docs = []
    for d in dirs:
        for f in glob.glob(os.path.join(d, "**", "*.*"), recursive=True):
            if f.endswith((".txt", ".md")):
                docs.append(open(f, encoding="utf-8", errors="ignore").read())
    return docs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--human", nargs="*", default=[]); ap.add_argument("--ai", nargs="*", default=[])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    rows = [r for f in a.files for r in read(f)]
    human, ai = load_docs(a.human), load_docs(a.ai)
    stat = collections.Counter(); freq = {}; phrases = []
    existing = L._parse(L.TEXT)[0]  # chỉ so với từ điển gốc, để chạy lại được nhiều lần
    pool = [{"phrase": e["phrase"], "level": e["level"]} for e in existing]
    seen = {norm(e["phrase"]) for e in existing}
    # từ đơn: theo dõi tần suất
    for r in rows:
        n = syl(r["phrase"].replace("...", " "))
        if n <= 2 and "..." not in r["phrase"]:
            freq[norm(r["phrase"])] = r
            continue
        if r["level"] == 0:
            stat["bỏ: điểm 0-2 chưa đủ mức"] += 1; continue
        if r["src"] == "f2":
            if r["level"] == 4 and n < 4: r["level"] = 3
            if n == 3: r["level"] = min(r["level"], 2)
        phrases.append(r)
    phrases.sort(key=lambda r: (-r["level"], len(r["phrase"])))
    kept = []
    for r in phrases:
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
    # từ đơn: loại từ quá phổ thông trong văn người viết
    fkept = []
    for n, r in freq.items():
        if n in seen: stat["từ đơn bỏ: trùng"] += 1; continue
        if human:
            rx = re.compile(r"(?<!\w)" + re.escape(n) + r"(?!\w)", re.I)
            share = sum(1 for t in human if rx.search(t)) / len(human)
            if share >= 0.2: stat["từ đơn bỏ: có trong >=20% bài người viết"] += 1; continue
        seen.add(n); fkept.append(n)
    lines = ["# Sinh bởi tools/import_xlsx.py từ các file Excel. Định dạng: mức|cụm|cờ|gợi ý. Dòng ~|từ là từ theo dõi tần suất.", ""]
    cats = collections.OrderedDict()
    for r in kept: cats.setdefault(r["cat"], []).append(r)
    for cat, rs in cats.items():
        hints = {r["hint"] for r in rs if r["cat_hint"]}
        if hints: lines.append("@" + cat + "|" + sorted(hints)[0].replace("|", "/"))
        lines.append("# " + cat)
        for r in rs:
            lines.append(f"{r['level']}|{r['phrase']}||{'' if r['cat_hint'] else r['hint'].replace('|', '/')}")
    lines.append("# từ đơn theo dõi tần suất")
    lines += [f"~|{w}" for w in sorted(fkept)]
    stat["CỤM nhập"] = len(kept); stat["TỪ ĐƠN nhập"] = len(fkept)
    by = collections.Counter(r["level"] for r in kept)
    print("Kết quả:", dict(stat)); print("Theo mức:", dict(sorted(by.items(), reverse=True)), "| nhóm:", len(cats))
    if not a.dry_run:
        open(os.path.join(ROOT, "humanize_viet", "lexicon_ext.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print("Đã ghi humanize_viet/lexicon_ext.txt")


if __name__ == "__main__":
    main()
