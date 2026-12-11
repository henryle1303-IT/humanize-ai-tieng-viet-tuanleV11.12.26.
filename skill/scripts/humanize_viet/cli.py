import argparse, json, sys
from .core import humanize, analyze
from .lexicon import LEVEL_NAME, load_learned, learned_level, export_md, lookup, GOI_Y
from . import learn as learnmod
from .modes import MODES
from . import profile as prof
from .verify import verify, report_verify, diff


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


def _voice(a, text, stream=None):
    if not a.profile:
        return
    p = prof.load(a.profile_path)
    if not p:
        print("[chưa có hồ sơ giọng: chạy --profile-learn]", file=stream or sys.stdout)
        return
    tips = prof.compare(text, p)
    print("\n[so với giọng của bạn] " + ("khớp, không có gì lệch rõ." if not tips else ""), file=stream or sys.stdout)
    for t in tips:
        print("  - " + t, file=stream or sys.stdout)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="humanize-viet", description="Viết lại tiếng Việt cho tự nhiên, bớt giọng AI.")
    ap.add_argument("file", nargs="?", help="File văn bản (bỏ trống để đọc stdin)")
    ap.add_argument("-o", "--out", help="Ghi kết quả ra file")
    ap.add_argument("--register", choices=list(MODES), default="chung",
                    help="Thể loại: " + "; ".join(f"{k} = {v['mo_ta']}" for k, v in MODES.items()))
    ap.add_argument("--check", action="store_true", help="Chỉ chấm điểm và liệt kê lỗi, không sửa")
    ap.add_argument("--json", action="store_true", help="Với --check: in JSON")
    ap.add_argument("--learn", nargs="+", metavar="FILE", help="Học cụm AI mới từ các file văn bản AI (nên >= 2 file)")
    ap.add_argument("--baseline", nargs="+", metavar="FILE", help="Với --learn: các file văn người viết để loại cụm phổ biến")
    ap.add_argument("--min-docs", type=int, default=2, help="Với --learn: cụm phải có trong ít nhất N file (mặc định 2)")
    ap.add_argument("--auto-learn", action="store_true", help="Khi chạy thường: nếu điểm >= 60 thì học luôn từ văn bản này")
    ap.add_argument("--list-learned", action="store_true", help="Liệt kê cụm đã học")
    ap.add_argument("--forget", metavar="CỤM", help="Xoá một cụm học nhầm và không học lại")
    ap.add_argument("--export-md", metavar="FILE", help="Tạo lại file tu-khoa.md từ từ điển hiện tại")
    ap.add_argument("--min-level", type=int, default=1, help="Với --export-md: chỉ ghi cụm từ mức này trở lên")
    ap.add_argument("--lookup", metavar="CỤM", help="Tra một cụm trong từ điển: mức, nhóm, gợi ý")
    ap.add_argument("--verify", nargs=2, metavar=("GỐC", "MỚI"), help="So bản gốc với bản viết lại: số, trích dẫn, tên riêng, phủ định, mức chắc chắn")
    ap.add_argument("--diff", action="store_true", help="Hiện chỗ đã đổi: [-xoá-] {+thêm+} (dùng với --verify hoặc khi viết lại)")
    ap.add_argument("--profile-learn", nargs="+", metavar="FILE", help="Học hồ sơ giọng riêng từ các bài bạn tự viết (nên 3 bài trở lên)")
    ap.add_argument("--profile", action="store_true", help="So văn bản với hồ sơ giọng riêng; không kèm file thì in tóm tắt hồ sơ")
    ap.add_argument("--profile-path", metavar="FILE", help="Đường dẫn hồ sơ giọng (mặc định ~/.humanize_viet/profile.json)")
    a = ap.parse_args(argv)
    if a.profile_learn:
        p, path = prof.learn([open(f, encoding="utf-8").read() for f in a.profile_learn], a.profile_path)
        print(prof.summary(p)); print(f"Đã lưu hồ sơ: {path}")
        return 0
    if a.profile and not a.file:
        p = prof.load(a.profile_path)
        print(prof.summary(p) if p else "Chưa có hồ sơ giọng. Chạy --profile-learn bai1.txt bai2.txt bai3.txt")
        return 0
    if a.verify:
        o, n = (open(f, encoding="utf-8").read() for f in a.verify)
        print(report_verify(verify(o, n)))
        if a.diff:
            print("\n" + diff(o, n))
        return 1 if any(i["muc"] == "lỗi" for i in verify(o, n)) else 0
    if a.learn:
        read = lambda fs: [open(f, encoding="utf-8").read() for f in fs]
        added, total = learnmod.learn(read(a.learn), read(a.baseline or []), a.min_docs)
        print(f"Học thêm {len(added)} cụm mới (tổng đã học: {total}).")
        for g in added[:50]:
            print("  +", g)
        return 0
    if a.list_learned:
        d = load_learned()
        for ph, info in sorted(d["phrases"].items(), key=lambda kv: -kv[1].get("docs", 0)):
            print(f"mức {learned_level(info.get('docs', 0))} | {info.get('docs', 0)} văn bản | {ph}")
        return 0
    if a.forget:
        learnmod.forget(a.forget)
        print(f"Đã loại: {a.forget}")
        return 0
    if a.lookup:
        rs = lookup(a.lookup)
        for e in rs[:30]:
            print(f"mức {e['level']} | {e['cat']} | {e['phrase']} | {e.get('hint') or GOI_Y.get(e['cat'], '')}")
        print("(không có trong từ điển)" if not rs else f"[{len(rs)} kết quả]")
        return 0
    if a.export_md:
        export_md(a.export_md, a.min_level)
        print(f"Đã ghi {a.export_md}")
        return 0
    text = open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read()
    if a.check:
        r = analyze(text, a.register)
        print(json.dumps(r, ensure_ascii=False, indent=2)) if a.json else report(r)
        _voice(a, text)
        return 0
    before = analyze(text, a.register)
    if a.auto_learn and before["score"] >= 60:
        learnmod.learn([text], min_docs=1)
        print("[đã học thêm từ văn bản này; kiểm tra bằng --list-learned]", file=sys.stderr)
    out = humanize(text, a.register)
    after = analyze(out, a.register)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(out + "\n")
    else:
        print(out)
    print(f"\n[điểm AI: {before['score']} -> {after['score']}]", file=sys.stderr)
    print("[" + report_verify(verify(text, out)).replace("\n", "\n ") + "]", file=sys.stderr)
    if a.diff:
        print("\n" + diff(text, out), file=sys.stderr)
    _voice(a, out, sys.stderr)
    print("[cụm mức 2 đến 4 còn lại cần viết lại thủ công: chạy --check để xem]", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
