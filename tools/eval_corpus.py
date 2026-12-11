"""Đo khả năng tách văn AI và văn người của bộ chấm điểm trên kho mẫu có nhãn của bạn.

Dùng: python tools/eval_corpus.py thu_muc_ai thu_muc_nguoi
Mỗi thư mục chứa các file .txt/.md (mỗi file một bài, tối thiểu 80 từ).
AUC 0,5 = không phân biệt được, 1,0 = tách hoàn toàn. Chỉ có ý nghĩa trên kho mẫu bạn đưa vào.
"""
import glob, os, statistics as st, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from humanize_viet.core import analyze


def load(d):
    out = []
    for f in glob.glob(os.path.join(d, "**", "*.*"), recursive=True):
        if f.endswith((".txt", ".md")):
            t = open(f, encoding="utf-8", errors="ignore").read()
            if len(t.split()) >= 80:
                out.append(t)
    return out


def auc(pos, neg):
    s = sum(1 if a > b else 0.5 if a == b else 0 for a in pos for b in neg)
    return s / (len(pos) * len(neg))


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    ai, hu = [analyze(t)["score"] for t in load(sys.argv[1])], [analyze(t)["score"] for t in load(sys.argv[2])]
    if not ai or not hu:
        print("Không đủ bài (cần file >= 80 từ ở cả hai thư mục).")
        return 1
    print(f"AI: {len(ai)} bài, điểm TB {st.mean(ai):.1f} | Người: {len(hu)} bài, điểm TB {st.mean(hu):.1f}")
    print(f"AUC = {auc(ai, hu):.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
