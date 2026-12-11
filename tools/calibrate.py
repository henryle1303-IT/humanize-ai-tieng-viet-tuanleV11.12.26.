"""Hiệu chỉnh trên kho văn bản của bạn: đo độ tách AI/người, tìm báo nhầm, đề xuất hạ mức cụm.

Dùng:
  python tools/calibrate.py --ai DIR... --human DIR... [--register hanh-chinh] [--holdout] [--apply] [--report FILE]

Đọc .txt, .md, .docx, .pdf (bỏ file dưới 30 từ). Kết quả:
  1. AUC, ngưỡng (95% bài người dưới mức này), tỷ lệ bài AI vượt ngưỡng.
  2. Bài người bị điểm cao oan, kèm các cụm gây ra.
  3. Cụm hay trúng văn người mà không đặc trưng cho AI -> đề xuất hạ một mức hoặc tắt.
  4. Nhóm cụm theo tỷ lệ trúng AI/người -> gợi ý hệ số cho chế độ thể loại.
--holdout: chia đôi kho, rút đề xuất từ nửa đầu và đo trên nửa sau, để thấy lợi thật chứ không phải khớp dữ liệu.
--apply: ghi đề xuất vào humanize_viet/lexicon_override.txt (giữ các dòng cũ).
"""
import argparse, collections, os, random, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from humanize_viet import core, lexicon as L
from humanize_viet.core import analyze, tone_norm, protect
from humanize_viet.docio import collect

MIN_HUMAN_SHARE = 0.03  # cụm trúng từ 3% bài người trở lên mới xét
MAX_LIFT = 2.0          # tỷ lệ trúng AI / trúng người dưới mức này thì không đặc trưng cho AI


def auc(pos, neg):
    if not pos or not neg:
        return float("nan")
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def doc_hits(text):
    prot = tone_norm(protect(text)[0])
    low = " ".join(prot.lower().split())
    return {e["phrase"] for e in core._ENTRIES if e["anchor"] in low and e["re"].search(prot)}


def phrase_stats(ai, hu):
    ha = collections.Counter(p for t in ai for p in doc_hits(t))
    hh = collections.Counter(p for t in hu for p in doc_hits(t))
    return ha, hh


def propose(ai, hu):
    ha, hh = phrase_stats(ai, hu)
    by = {e["phrase"]: e for e in core._ENTRIES}
    plain = {" ".join(re.findall(r"\w+", tone_norm(p).lower())): p for p in by}
    out = []
    for p, n_h in hh.items():
        sh = n_h / len(hu)
        if sh < MIN_HUMAN_SHARE or n_h < 2:
            continue
        sa = ha.get(p, 0) / max(len(ai), 1)
        lift = (sa + 1e-9) / sh
        if lift >= MAX_LIFT:
            continue
        e = by[p]
        new = 0 if (e["level"] == 1 or lift < 0.7) else e["level"] - 1
        # giữ bất biến "cụm dài phải mức cao hơn cụm ngắn nằm trong nó": nếu vỡ thì tắt hẳn
        if new:
            me = " " + " ".join(re.findall(r"\w+", tone_norm(p).lower())) + " "
            for k, q in plain.items():
                if q != p and f" {k} " in me and by[q]["level"] >= new:
                    new = 0
                    break
        out.append({"phrase": p, "cat": e["cat"], "old": e["level"], "new": new,
                    "human": f"{n_h}/{len(hu)}", "ai": f"{ha.get(p, 0)}/{len(ai)}", "lift": round(lift, 2)})
    return sorted(out, key=lambda r: (r["lift"], -int(r["human"].split("/")[0])))


def evaluate(ai, hu, register):
    sa = [analyze(t, register)["score"] for t in ai]
    sh = sorted(analyze(t, register)["score"] for t in hu)
    thr = sh[int(0.95 * (len(sh) - 1))] if sh else 0
    return {"auc": auc(sa, sh), "thr": thr, "ai_over": sum(s > thr for s in sa) / max(len(sa), 1),
            "hu_mean": sum(sh) / max(len(sh), 1), "ai_mean": sum(sa) / max(len(sa), 1)}


def with_overrides(ov, fn):
    """Chạy fn với bộ điều chỉnh tạm (không ghi file)."""
    saved = L.load_overrides
    base = saved()
    L.load_overrides = lambda: {**base, **ov}
    core.reload()
    try:
        return fn()
    finally:
        L.load_overrides = saved
        core.reload()


def fmt(r):
    return (f"AUC {r['auc']:.3f} | ngưỡng {r['thr']} | {r['ai_over']:.0%} bài AI vượt ngưỡng | "
            f"điểm TB người {r['hu_mean']:.1f}, AI {r['ai_mean']:.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ai", nargs="+", required=True)
    ap.add_argument("--human", nargs="+", required=True)
    ap.add_argument("--register", default="chung")
    ap.add_argument("--holdout", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--report", help="Ghi báo cáo chi tiết ra file")
    a = ap.parse_args()
    ai = [t for _, t in collect(a.ai)]
    hu_docs = collect(a.human)
    hu = [t for _, t in hu_docs]
    print(f"Kho: {len(ai)} bài AI, {len(hu)} bài người | chế độ {a.register}")
    print("Hiện tại:", fmt(evaluate(ai, hu, a.register)))
    lines = []

    if a.holdout:
        rnd = random.Random(0)
        ia, ih = list(range(len(ai))), list(range(len(hu)))
        rnd.shuffle(ia); rnd.shuffle(ih)
        A1, A2 = [ai[i] for i in ia[::2]], [ai[i] for i in ia[1::2]]
        H1, H2 = [hu[i] for i in ih[::2]], [hu[i] for i in ih[1::2]]
        props = propose(A1, H1)
        ov = {r["phrase"].lower(): r["new"] for r in props}
        print(f"\nKiểm tra chéo: rút {len(props)} đề xuất từ nửa đầu, đo trên nửa sau")
        print("  nửa sau, trước:", fmt(evaluate(A2, H2, a.register)))
        print("  nửa sau, sau  :", fmt(with_overrides(ov, lambda: evaluate(A2, H2, a.register))))

    props = propose(ai, hu)
    print(f"\nĐề xuất hạ mức ({len(props)} cụm, từ toàn kho):")
    for r in props[:40]:
        print(f"  {r['phrase']} | {r['cat']} | mức {r['old']} -> {r['new'] or 'tắt'} | trúng người {r['human']}, AI {r['ai']}, tỷ lệ {r['lift']}")
    ov = {r["phrase"].lower(): r["new"] for r in props}
    after = with_overrides(ov, lambda: evaluate(ai, hu, a.register))
    print("Nếu áp dụng (đo trên chính kho này, sẽ lạc quan hơn thực tế):", fmt(after))

    res = evaluate(ai, hu, a.register)
    fps = [(analyze(t, a.register), p) for p, t in hu_docs]
    fps = sorted([x for x in fps if x[0]["score"] > res["thr"] * 0.8 and x[0]["score"] >= 15], key=lambda x: -x[0]["score"])
    print(f"\nBài người điểm cao nhất ({len(fps)} bài từ 80% ngưỡng trở lên):")
    for r, p in fps[:10]:
        top = [h["noi_dung"] for h in r["hits"] if h["muc"] >= 1][:4]
        print(f"  {r['score']:3d} {os.path.basename(p)} | {'; '.join(top)}")

    ha, hh = phrase_stats(ai, hu)
    cat_of = {e["phrase"]: e["cat"] for e in core._ENTRIES}
    ca, ch = collections.Counter(), collections.Counter()
    for p, n in ha.items(): ca[cat_of[p]] += n
    for p, n in hh.items(): ch[cat_of[p]] += n
    print("\nNhóm cụm trúng văn người nhiều (lượt trúng trên 100 bài; tỷ lệ AI/người thấp thì nên hạ hệ số ở chế độ này):")
    rows = sorted(((c, ca[c] / len(ai) * 100, ch[c] / len(hu) * 100) for c in ch), key=lambda x: -x[2])
    for c, va, vh in rows[:15]:
        print(f"  {c}: AI {va:.0f}, người {vh:.0f}, tỷ lệ {va / vh if vh else float('inf'):.1f}"
              + ("  -> gợi ý hệ số 0.5" if vh >= 5 and va / vh < 1.5 else ""))

    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            for r in props:
                f.write(f"{r['new']}|{r['phrase']}|cũ {r['old']}; người {r['human']}; AI {r['ai']}; tỷ lệ {r['lift']}\n")
        print(f"\nĐã ghi danh sách đầy đủ: {a.report}")
    if a.apply and props:
        old = open(L.OVERRIDE_PATH, encoding="utf-8").read() if os.path.exists(L.OVERRIDE_PATH) else \
            "# Sinh bởi tools/calibrate.py. Dòng 'mức|cụm|lý do'; mức 0 = tắt. Sửa tay được.\n"
        have = {l.split("|")[1].strip().lower() for l in old.splitlines() if l and not l.startswith("#") and "|" in l}
        add = [f"{r['new']}|{r['phrase']}|{a.register}: người {r['human']}, AI {r['ai']}, tỷ lệ {r['lift']}"
               for r in props if r["phrase"].lower() not in have]
        with open(L.OVERRIDE_PATH, "w", encoding="utf-8") as f:
            f.write(old.rstrip("\n") + "\n" + "\n".join(add) + "\n")
        print(f"\nĐã ghi {len(add)} dòng vào {L.OVERRIDE_PATH}")


if __name__ == "__main__":
    main()
