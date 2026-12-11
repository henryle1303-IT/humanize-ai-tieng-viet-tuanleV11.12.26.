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
