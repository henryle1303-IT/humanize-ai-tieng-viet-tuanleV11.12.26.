"""Bộ kiểm thử bản viết lại.

Dùng:
  python tools/eval_rewrite.py                      # chấm bản viết lại tự động của công cụ
  python tools/eval_rewrite.py --outputs DIR        # chấm bản do mô hình/người viết lại (cùng tên file với evals/cases)
  python tools/eval_rewrite.py --save DIR           # ghi bản viết lại tự động ra DIR để so

Mỗi ca trong evals/cases/*.txt có dòng đầu "# the-loai: <chế độ>". Tiêu chí ĐẠT:
  1. Không có lỗi toàn vẹn (số liệu, trích dẫn không mất, không thêm).
  2. Điểm AI không tăng; với ca có điểm gốc >= 20 thì phải giảm.
  3. Ca văn người (điểm gốc < 15) thì bản sửa đổi không quá 10% số từ.
Phần đánh giá độ tự nhiên, giữ ý, giữ giọng thì chấm tay theo evals/phieu-cham.md.
"""
import argparse, difflib, glob, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from humanize_viet.core import analyze, humanize
from humanize_viet.verify import verify


def load(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    mode = "chung"
    if lines and lines[0].startswith("# the-loai:"):
        mode = lines[0].split(":", 1)[1].strip()
        lines = lines[1:]
    return mode, "\n".join(lines).strip()


def changed(a, b):
    aw, bw = a.split(), b.split()
    sm = difflib.SequenceMatcher(None, aw, bw, autojunk=False)
    same = sum(blk.size for blk in sm.get_matching_blocks())
    return 1 - same / max(len(aw), 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=os.path.join(ROOT, "evals", "cases"))
    ap.add_argument("--outputs", help="Thư mục bản viết lại cần chấm")
    ap.add_argument("--save", help="Ghi bản viết lại tự động ra thư mục này")
    a = ap.parse_args()
    rows, ok_all = [], 0
    files = sorted(glob.glob(os.path.join(a.cases, "*.txt")))
    for f in files:
        name = os.path.basename(f)
        mode, src = load(f)
        if a.outputs:
            p = os.path.join(a.outputs, name)
            if not os.path.exists(p):
                rows.append((name, mode, "thiếu bản viết lại")); continue
            out = open(p, encoding="utf-8").read().strip()
        else:
            out = humanize(src, mode)
            if a.save:
                os.makedirs(a.save, exist_ok=True)
                open(os.path.join(a.save, name), "w", encoding="utf-8").write(out + "\n")
        b, c = analyze(src, mode), analyze(out, mode)
        iss = verify(src, out)
        err = [i for i in iss if i["muc"] == "lỗi"]
        chk = [i for i in iss if i["muc"] != "lỗi"]
        ch = changed(src, out)
        why = []
        if err: why.append("lỗi toàn vẹn: " + "; ".join(f"{i['nhom']} mất {i['mat']} thêm {i['them']}" for i in err))
        if c["score"] > b["score"]: why.append("điểm tăng")
        if b["score"] >= 20 and c["score"] >= b["score"]: why.append("điểm không giảm")
        if b["score"] < 15 and ch > 0.10: why.append(f"văn người bị sửa {ch:.0%}")
        ok = not why
        ok_all += ok
        cvb = "-" if b["cv"] is None else b["cv"]; cva = "-" if c["cv"] is None else c["cv"]
        rows.append((name, mode, f"{'ĐẠT ' if ok else 'TRƯỢT'} | điểm {b['score']}->{c['score']} | nhịp {cvb}->{cva} | đổi {ch:.0%}"
                     + (f" | cần xem: {', '.join(i['nhom'] for i in chk)}" if chk else "") + (" | " + "; ".join(why) if why else "")))
    for r in rows:
        print(f"{r[0]:28s} {r[1]:11s} {r[2]}")
    print(f"\nĐạt {ok_all}/{len(files)} ca.")
    return 0 if ok_all == len(files) else 1


if __name__ == "__main__":
    sys.exit(main())
