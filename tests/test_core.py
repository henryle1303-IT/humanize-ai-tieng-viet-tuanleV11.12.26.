from humanize_viet import humanize, analyze

SAMPLE = ("Trong bối cảnh hiện nay, công nghệ đóng vai trò quan trọng. "
          "Không thể phủ nhận rằng việc sử dụng AI mang lại lợi ích. "
          "Hy vọng bài viết này hữu ích cho bạn.")

def test_removes_cliches():
    out = humanize(SAMPLE)
    assert "Trong bối cảnh" not in out
    assert "phủ nhận" not in out
    assert "Hy vọng" not in out
    assert "dùng AI" in out
    assert out[0].isupper()

def test_keeps_numbers():
    assert "35%" in humanize("Không thể phủ nhận rằng doanh thu tăng 35% so với 2025.")

def test_score_drops():
    assert analyze(humanize(SAMPLE))["score"] < analyze(SAMPLE)["score"]

def test_chatbot_and_academic():
    t = 'Chắc chắn rồi! Mô hình đạt 94,7%; thời gian giảm 30%. Phương pháp "học sâu" giúp bạn.'
    out = humanize(t, "hoc-thuat")
    assert "Chắc chắn" not in out and ";" not in out
    assert "“học sâu”" in out and "94,7%" in out and "bạn" not in out

def test_no_change_when_clean():
    t = "Mai mình họp lúc 9 giờ, nhớ mang laptop."
    assert humanize(t) == t


from humanize_viet.core import protect, restore


def test_protect_roundtrip():
    t = 'Theo Nghị định 30/2020/NĐ-CP và [12], "không thể phủ nhận rằng" là nguyên văn (Nguyen, 2024).'
    p, st = protect(t)
    assert restore(p, st) == t
    assert "30/2020" not in p and "[12]" not in p


def test_quote_and_legal_untouched():
    t = 'Nghị định 30/2020/NĐ-CP ghi: "Không thể phủ nhận rằng điều này đúng". Hơn bao giờ hết, cần làm.'
    out = humanize(t)
    assert "30/2020/NĐ-CP" in out and '"Không thể phủ nhận rằng điều này đúng"' in out
    assert "Hơn bao giờ hết" not in out


def test_levels_and_no_double_count():
    r = analyze("Mở khóa tiềm năng. Bên cạnh đó, nhà trường nâng cao hiệu quả hoạt động.")
    muc = {h["noi_dung"]: h["muc"] for h in r["hits"]}
    assert muc["Mở khóa tiềm năng"] == 4
    assert "Bên cạnh đó" not in muc  # mức 1 chỉ tính khi lặp
    assert muc["Nâng cao hiệu quả hoạt động"] == 2


def test_longest_first():
    r = analyze("Trong bối cảnh hiện nay, hệ thống hoạt động.")
    assert [h["noi_dung"] for h in r["hits"] if h["loai"] == "cụm"] == ["Trong bối cảnh hiện nay"]


def test_structure_patterns():
    r = analyze("Chuyển đổi số không còn là lựa chọn mà là yêu cầu tất yếu. Đổi mới chính là chìa khóa.")
    labels = [h["noi_dung"] for h in r["hits"] if h["loai"] == "cấu trúc"]
    assert any("không còn là lựa chọn" in l for l in labels)
    assert any("chìa khóa" in l for l in labels)


def test_level1_counts_when_repeated():
    r = analyze("Ngoài ra, A tăng. Ngoài ra, B giảm. Ngoài ra, C đổi.")
    assert any(h["nhom"] == "từ nối đầu câu dày" and h["so_lan"] == 3 for h in r["hits"])


def test_learn_and_forget(tmp_path, monkeypatch):
    import humanize_viet.lexicon as lx
    from humanize_viet import learn as lm
    from humanize_viet import core
    monkeypatch.setattr(lx, "LEARNED_PATH", str(tmp_path / "learned.json"))
    ai = ["Chúng ta cùng kiến tạo hệ sinh thái giáo dục. Giải pháp mở ra không gian học tập sáng tạo.",
          "Nhà trường xây dựng không gian học tập sáng tạo cho mọi người. Học viên tăng 20%.",
          "Công ty cần không gian học tập sáng tạo. Doanh thu quý 3 là 5 tỷ."]
    human = ["Hôm nay mình đi chợ mua rau. Trời mưa nên về sớm.", "Báo cáo quý 3 đã nộp cho phòng kế toán."]
    added, total = lm.learn(ai, human, min_docs=3)
    assert "không gian học tập sáng tạo" in added
    r = core.analyze("Cần không gian học tập sáng tạo. Họ cũng muốn không gian học tập sáng tạo.")
    assert any(h["nhom"] == "học tự động" for h in r["hits"])  # học từ 3 văn bản = mức 1, lặp 2 lần nên tính
    lm.forget(added[0])
    assert added[0] not in lx.load_learned()["phrases"]
    assert added[0] in lx.load_learned()["ignore"]
    core.reload()


def test_new_batch():
    t = ("Trong thế giới hiện đại không ngừng biến đổi, đây là một con dao hai lưỡi. "
         "Cuối cùng nhưng không kém phần quan trọng, hãy biến thách thức thành cơ hội.")
    muc = {h["noi_dung"]: h["muc"] for h in analyze(t)["hits"] if h["loai"] == "cụm"}
    assert muc["Trong thế giới hiện đại không ngừng biến đổi"] == 4
    assert muc["Một con dao hai lưỡi"] == 3
    assert muc["Cuối cùng nhưng không kém phần quan trọng"] == 4
    assert "Biến thách thức thành cơ hội" in muc
    out = humanize(t)
    assert "không ngừng biến đổi" not in out and "Cuối cùng nhưng" not in out


def test_triple_and_bullets():
    t = ("Giải pháp nhanh chóng, hiệu quả và bền vững. Quy trình đơn giản, rõ ràng và minh bạch. "
         "Hệ thống ổn định, an toàn và tiện lợi.\n- **Hiệu năng**: tăng tốc.\n- **Chi phí**: giảm.")
    nh = [h["nhom"] for h in analyze(t)["hits"]]
    assert "quy tắc bộ ba" in nh and "cấu trúc câu" in nh


def test_optional_word_syntax():
    for t in ("Không dừng lại ở đó, hệ thống còn tốt.", "Không chỉ dừng lại ở đó, hệ thống còn tốt."):
        assert any(h["noi_dung"] == "Không [chỉ] dừng lại ở đó" for h in analyze(t)["hits"])


def test_no_double_count():
    # cụm đã khớp từ điển thì không bị tính lại bởi mẫu cấu trúc, 'một cách' hay từ ADJ
    r = analyze("Đây không chỉ là mục tiêu mà còn là sứ mệnh. Thực hiện một cách hiệu quả. Đóng vai trò then chốt.")
    assert not any(h["loai"] == "cấu trúc" for h in r["hits"])
    assert not any(h["loai"] == "hình thức" and "một cách" in h["noi_dung"] for h in r["hits"])
    assert not any(h["nhom"] == "tính từ/danh từ trừu tượng" for h in r["hits"])


def test_lexicon_has_no_redundant_entries():
    import re
    from humanize_viet import lexicon as lx
    es = lx._static_entries()
    from humanize_viet.core import tone_norm
    norm = lambda p: " ".join(re.findall(r"\w+", tone_norm(p).lower()))
    plain = [(f" {norm(e['phrase'])} ", e) for e in es if "..." not in e["phrase"] and "[" not in e["phrase"]]
    assert len({norm(e["phrase"]) for e in es}) == len(es)
    for s, a in plain:
        for l, b in plain:
            if s != l and s in l:
                assert b["level"] > a["level"], (a["phrase"], b["phrase"])



def _para(lens):
    # tạo đoạn văn có các câu với số từ cho trước
    return " ".join(" ".join(["từ"] * n) + "." for n in lens)


def test_rhythm_uniform_vs_varied():
    uniform = analyze(_para([15, 14, 16, 15, 15, 14, 16, 15]))
    varied = analyze(_para([3, 22, 5, 31, 2, 14, 4, 27]))
    assert uniform["cv"] < 0.2 < 0.45 < varied["cv"]
    assert uniform["nhip"] > varied["nhip"] == 0
    assert any(h["nhom"] == "nhịp câu đều" for h in uniform["hits"])
    assert uniform["score"] > varied["score"]


def test_human_signals_reduce_score():
    base = "Hệ thống xử lý đơn hàng nhanh. " * 6
    casual = base + "Thật ra mình thấy ổn đấy. Chắc là dùng được nhé."
    a, b = analyze(base), analyze(casual)
    assert b["diem_nguoi"] > 0 and any(h["nhom"] == "tín hiệu người" for h in b["hits"])


def test_short_text_has_no_rhythm_penalty():
    r = analyze("Mai họp lúc 9 giờ. Nhớ mang laptop.")
    assert r["cv"] is None and r["nhip"] == 0


def test_skill_copy_in_sync():
    import pathlib, filecmp
    r = pathlib.Path(__file__).resolve().parent.parent
    for f in (r / "humanize_viet").glob("*"):
        if f.suffix in (".py", ".txt"):
            assert filecmp.cmp(f, r / "skill/scripts/humanize_viet" / f.name, shallow=False), f"{f.name} lệch: chạy python tools/sync_skill.py"


def test_lookup():
    from humanize_viet.lexicon import lookup
    assert lookup("Trong bối cảnh hiện nay")
    assert not lookup("xin chào các bạn nhỏ")


def test_vary_rhythm_splits_long_uniform_sentences():
    from humanize_viet.core import humanize, analyze
    t = " ".join(["Phòng đào tạo tổng hợp điểm của từng lớp sau mỗi kỳ thi cuối học kỳ, nhưng các khoa vẫn cần đối chiếu lại với kế hoạch giảng dạy đã duyệt từ đầu năm."] * 6)
    out = humanize(t)
    assert analyze(out)["cv"] > analyze(t)["cv"]
    assert "Nhưng các khoa" in out
    assert out.count("đã duyệt từ đầu năm") == 6  # không mất chữ


def test_vary_rhythm_keeps_varied_text():
    from humanize_viet.core import _vary_rhythm
    t = "Ngắn thôi. Câu này dài hơn một chút và có thêm vài từ nữa để làm nền, nhưng vẫn ổn. Ừ. Thế là xong việc hôm nay. Mai tính tiếp."
    assert _vary_rhythm(t) == t


def test_merge_short_sentences():
    from humanize_viet.core import _merge_short
    assert _merge_short("Hệ thống lưu điểm. Đồng thời gửi báo cáo cho khoa.") == "Hệ thống lưu điểm, đồng thời gửi báo cáo cho khoa."
    long = "Hệ thống lưu điểm của toàn bộ sinh viên trong nhiều năm liền nhau qua các học kỳ. Đồng thời gửi báo cáo."
    assert _merge_short(long) == long


def test_verify_detects_lost_facts():
    from humanize_viet.verify import verify
    iss = {i["nhom"]: i for i in verify("Theo [3], doanh thu 12,5 tỷ năm 2023, không giảm.", "Doanh thu 12 tỷ, giảm.")}
    assert iss["so"]["muc"] == "lỗi" and "12,5" in iss["so"]["mat"] and "12" in iss["so"]["them"]
    assert iss["trích dẫn, nguyên văn"]["mat"] == ["[3]"]
    assert "không" in iss["phủ định"]["mat"]


def test_verify_clean_when_unchanged_and_diff():
    from humanize_viet.verify import verify, diff
    t = "Ông Nguyễn Văn An báo cáo 5 mục."
    assert verify(t, t) == []
    assert "{+Dùng+}" in diff("Sử dụng máy.", "Dùng máy.") and "[-Sử dụng-]" in diff("Sử dụng máy.", "Dùng máy.")


def test_humanize_keeps_content_sentence_after_lead_in():
    from humanize_viet.core import humanize
    from humanize_viet.verify import verify
    t = "Hãy cùng khám phá quy trình gồm 3 bước: chọn ứng dụng, nhập dữ liệu và kiểm tra."
    assert not [i for i in verify(t, humanize(t)) if i["muc"] == "lỗi"]
    assert humanize("Hãy cùng khám phá.").strip() == ""


def test_register_modes_change_weights():
    from humanize_viet.core import analyze
    t = "Khoa triển khai đồng bộ các giải pháp nâng cao chất lượng đào tạo. Công tác kiểm định chất lượng được chú trọng. Nhà trường quan tâm đến công tác đảm bảo chất lượng."
    assert analyze(t, "hanh-chinh")["points"] <= analyze(t, "chung")["points"]
    assert analyze(t, "khong-co")["score"] == analyze(t)["score"]  # chế độ lạ thì như chung


def test_profile_learn_and_compare(tmp_path):
    from humanize_viet import profile as P
    mine = ["Mình chạy thử rồi. Lỗi vẫn còn. Mai mình sửa tiếp nhé.", "Xong rồi đó. Bạn xem giúp mình nha. Chỗ số liệu hơi lệch."]
    p, path = P.learn(mine, str(tmp_path / "p.json"))
    assert P.load(path)["xung_ho"].get("mình")
    long = ("Chúng tôi xin trân trọng thông báo rằng hệ thống sẽ được nâng cấp toàn diện nhằm đáp ứng tốt hơn nhu cầu ngày càng cao của khách hàng trong thời gian tới. " * 5)
    tips = P.compare(long, p)
    assert any("Câu trung bình" in t for t in tips) and any("xưng" in t for t in tips)


def test_eval_cases_pass():
    import subprocess, sys, pathlib
    r = pathlib.Path(__file__).resolve().parent.parent
    out = subprocess.run([sys.executable, str(r / "tools" / "eval_rewrite.py")], capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stdout
