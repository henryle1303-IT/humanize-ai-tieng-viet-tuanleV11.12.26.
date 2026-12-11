"""Chế độ ngữ cảnh (thể loại). Mỗi chế độ nhân trọng số cho một số nhóm cụm và cho phần nhịp câu.

Hệ số < 1: nhóm đó trong thể loại này thường là thuật ngữ hoặc khuôn bắt buộc, chỉ tính nhẹ.
Hệ số > 1: nhóm đó trong thể loại này là dấu hiệu AI rõ hơn.
Các hệ số đặt theo kinh nghiệm biên tập, CHƯA đo trên kho văn bản có nhãn của từng thể loại.
"""

MODES = {
    "chung": {"mo_ta": "Văn bản thông thường (mặc định)", "nhom": {}, "nhip": 1.0, "tach_cau": True},
    "hoc-thuat": {
        "mo_ta": "Luận văn, bài báo khoa học, đề cương",
        "nhom": {"học thuật & giáo dục": 0.3, "báo cáo khoa học": 0.5, "báo cáo khoa học và lập luận": 0.5,
                 "công nghệ & chuyển đổi số": 0.5, "công nghệ, ai và chuyển đổi số": 0.5,
                 "giáo dục và phát triển người học": 0.5, "kinh doanh & quản trị": 0.6,
                 "câu dẫn kiểu chatbot": 1.5, "phản hồi hội thoại và lời đệm": 1.5},
        "nhip": 0.7, "tach_cau": True},
    "hanh-chinh": {
        "mo_ta": "Báo cáo, tờ trình, kế hoạch, công văn, hồ sơ kiểm định",
        "nhom": {"hành chính chung chung": 0.4, "biến thể cụm từ hành chính trừu tượng": 0.5,
                 "kiểm định và cải tiến chất lượng": 0.4, "nhận xét hạn chế và nguyên nhân": 0.5,
                 "kiến nghị và giải pháp thiếu đầu ra": 0.7, "ngôn ngữ quản trị và chiến lược": 0.5,
                 "chỉ đạo, giao nhiệm vụ bằng văn nói": 0.7, "kinh doanh & quản trị": 0.5,
                 "học thuật & giáo dục": 0.5, "giáo dục và phát triển người học": 0.6,
                 "câu dẫn kiểu chatbot": 1.5, "marketing & truyền thông": 1.3, "đời sống & phát triển bản thân": 1.3},
        "nhip": 0.6, "tach_cau": True},
    "giao-an": {
        "mo_ta": "Giáo án, kế hoạch bài dạy, đề cương học phần",
        "nhom": {"học thuật & giáo dục": 0.3, "giáo dục và phát triển người học": 0.4,
                 "khai giảng và định hướng năm học": 0.7, "kiểm định và cải tiến chất lượng": 0.6,
                 "câu dẫn kiểu chatbot": 1.5},
        "nhip": 0.5, "tach_cau": False},
    "phat-bieu": {
        "mo_ta": "Bài phát biểu, diễn văn, lời dẫn chương trình",
        "nhom": {"khai mạc và chào mừng": 0.6, "cảm ơn và ghi nhận": 0.6, "bế mạc, lời chúc và kết thúc": 0.6},
        "nhip": 0.8, "tach_cau": True},
    "mxh": {
        "mo_ta": "Bài đăng mạng xã hội, quảng cáo, blog",
        "nhom": {"marketing & truyền thông": 1.2, "câu dẫn kiểu chatbot": 1.3, "khẩu hiệu": 1.2,
                 "phản hồi hội thoại và lời đệm": 0.6},
        "nhip": 1.0, "tach_cau": True},
    "email": {
        "mo_ta": "Email, tin nhắn công việc",
        "nhom": {"câu dẫn kiểu chatbot": 1.3, "phản hồi hội thoại và lời đệm": 0.6, "cảm ơn và ghi nhận": 0.7},
        "nhip": 0.8, "tach_cau": True},
}


def get(name):
    return MODES.get(name or "chung", MODES["chung"])
