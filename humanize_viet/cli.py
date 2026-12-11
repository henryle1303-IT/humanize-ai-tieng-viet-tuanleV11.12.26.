import argparse, json, sys
from .core import humanize, analyze
from .lexicon import LEVEL_NAME


def report(r):
    print(f"Điểm giọng AI: {r['score']}/100 ({r['words']} từ, {r['points']} điểm trọng số)")
    last = None
    for h in r["hits"]:
        key = h["muc"]
        if key != last:
            print(f"\n[{LEVEL_NAME.get(key, key)}]")
            last = key
        print(f"  {h['so_lan']}x {h['nhom']}: {h['noi_dung']}")
        if h["goi_y"]:
            print(f"      gợi ý: {h['goi_y']}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="humanize-viet", description="Viết lại tiếng Việt cho tự nhiên, bớt giọng AI.")
    ap.add_argument("file", nargs="?", help="File văn bản (bỏ trống để đọc stdin)")
    ap.add_argument("-o", "--out", help="Ghi kết quả ra file")
    ap.add_argument("--register", choices=["chung", "hoc-thuat"], default="chung", help="Thể loại")
    ap.add_argument("--check", action="store_true", help="Chỉ chấm điểm và liệt kê lỗi, không sửa")
    ap.add_argument("--json", action="store_true", help="Với --check: in JSON")
    a = ap.parse_args(argv)
    text = open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read()
    if a.check:
        r = analyze(text)
        print(json.dumps(r, ensure_ascii=False, indent=2)) if a.json else report(r)
        return 0
    before, out = analyze(text), humanize(text, a.register)
    after = analyze(out)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out + "\n")
    else:
        print(out)
    print(f"\n[điểm AI: {before['score']} -> {after['score']}]", file=sys.stderr)
    print("[cụm mức 2 đến 4 còn lại cần viết lại thủ công: chạy --check để xem]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
