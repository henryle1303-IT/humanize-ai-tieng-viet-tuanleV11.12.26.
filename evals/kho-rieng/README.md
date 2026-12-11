# Kho đo riêng (không đưa lên GitHub)

Đặt văn bản thật của bạn vào đây để đo và hiệu chỉnh. Thư mục này nằm trong .gitignore, chỉ README được đưa lên repo.

Cấu trúc:
  ai/<the-loai>/...      bản do AI viết (ChatGPT, Gemini, NotebookLM...)
  nguoi/<the-loai>/...   bản người viết (nên lấy văn bản trước 2023 để chắc chắn không dùng AI)
<the-loai> là một trong: chung, email, mxh, hanh-chinh, giao-an, hoc-thuat, phat-bieu.
Nhận .txt, .md, .docx, .pdf. File dưới 30 từ bị bỏ qua.

Chạy cho một thể loại:
  python tools/calibrate.py --ai evals/kho-rieng/ai/hanh-chinh --human evals/kho-rieng/nguoi/hanh-chinh --register hanh-chinh --holdout
Thêm --apply để ghi đề xuất hạ mức vào humanize_viet/lexicon_override.txt (xem lại trước khi commit).
Nên có ít nhất 10 bài mỗi bên cho mỗi thể loại; dưới mức đó kết quả chỉ để tham khảo.
