import argparse, sys
from .core import humanize, analyze


def main(argv=None):
    ap = argparse.ArgumentParser(prog="humanize-viet", description="Viết lại tiếng Việt cho tự nhiên, bớt giọng AI.")
    ap.add_argument("file", nargs="?", help="File văn bản (bỏ trống để đọc stdin)")
    ap.add_argument("-o", "--out", help="Ghi kết quả ra file")
    ap.add_argument("--register", choices=["chung","hoc-thuat"], default="chung", help="Thể loại: chung hoặc hoc-thuat")
    ap.add_argument("--check", action="store_true", help="Chỉ chấm điểm giọng AI, không sửa")
    a = ap.parse_args(argv)
    text = open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read()
    if a.check:
        r = analyze(text)
        print(f"Điểm giọng AI: {r['score']}/100 ({r['words']} từ)")
        for k, v in r["hits"].items():
            print(f"  {v}x {k}")
        return 0
    before, out = analyze(text), humanize(text, a.register)
    after = analyze(out)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out + "\n")
    else:
        print(out)
    print(f"\n[điểm AI: {before['score']} -> {after['score']}]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
