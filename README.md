# humanize-ai-viet

Công cụ viết lại tiếng Việt cho tự nhiên, bớt giọng AI.

Dùng:
  python -m humanize_viet bai.txt            # in bản đã sửa
  python -m humanize_viet bai.txt -o ra.txt  # ghi ra file
  python -m humanize_viet --check bai.txt    # chỉ chấm điểm + liệt kê lỗi
  cat bai.txt | python -m humanize_viet

Cách hoạt động: luật regex ở humanize_viet/rules.py (xoá cụm sáo, đổi từ trịnh trọng sang từ thường, bỏ câu kết kiểu chatbot) rồi chấm điểm mật độ dấu hiệu AI. Luật chỉ xử lý lỗi chắc chắn; phần nhịp câu, ví dụ cụ thể cần LLM, dùng PROMPT.md.

Thêm luật: sửa rules.py. Test: pytest
