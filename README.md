# humanize-ai-viet

Công cụ viết lại tiếng Việt cho tự nhiên, bớt giọng AI.

Dùng:
  python -m humanize_viet bai.txt            # in bản đã sửa
  python -m humanize_viet bai.txt -o ra.txt  # ghi ra file
  python -m humanize_viet --check bai.txt    # chỉ chấm điểm + liệt kê lỗi
  cat bai.txt | python -m humanize_viet

Cách hoạt động: luật regex ở humanize_viet/rules.py (xoá cụm sáo, đổi từ trịnh trọng sang từ thường, bỏ câu kết kiểu chatbot) rồi chấm điểm mật độ dấu hiệu AI. Luật chỉ xử lý lỗi chắc chắn; phần nhịp câu, ví dụ cụ thể cần LLM, dùng PROMPT.md.

Thêm luật: sửa rules.py. Test: pytest

Skill (thư mục skill/):
  SKILL.md   quy trình và chế độ đầu ra
  goi-y.md   gợi ý đọc trước: thể loại, mức sửa, câu hỏi nhanh, đừng sửa nhầm
  quy-tac.md quy tắc viết lại
  vi-du.md   ví dụ trước và sau
  scripts/   bản sao công cụ chấm điểm (đồng bộ với humanize_viet khi sửa luật)

Chế độ học thuật: python -m humanize_viet bai.txt --register hoc-thuat

Từ điển cụm AI: humanize_viet/lexicon.py (2212 cụm, 42 nhóm, 4 mức trọng số, 28 mẫu cấu trúc, nhóm tính từ).
Thêm cụm: thêm dòng "mức|cụm" (thêm "|d" nếu xoá được khi đứng đầu câu), rồi tạo lại skill/tu-khoa.md.

Tự học:
  python -m humanize_viet --learn ai1.txt ai2.txt ai3.txt --baseline nguoi1.txt   # thêm cụm AI mới
  python -m humanize_viet --list-learned                                         # xem cụm đã học
  python -m humanize_viet --forget "cụm học nhầm"                                # loại bỏ
  python -m humanize_viet bai.txt --auto-learn                                   # điểm >= 60 thì học luôn
  python -m humanize_viet --export-md skill/tu-khoa.md                           # tạo lại tu-khoa.md
Cụm học được lưu ở humanize_viet/learned.json (đổi bằng biến môi trường HUMANIZE_VIET_LEARNED).

Điểm giọng AI = cụm trọng số + nhịp câu đều - tín hiệu người. Đo trên kho mẫu có nhãn của bạn:
  python tools/eval_corpus.py thu_muc_ai thu_muc_nguoi    # in AUC, 0,5 là không phân biệt, 1,0 là tách hoàn toàn

Nhập từ điển từ file Excel (có kiểm soát, chạy lại được nhiều lần, cần openpyxl):
  python tools/import_xlsx.py FILE1.xlsx FILE2.xlsx --human thu_muc_van_nguoi ...   # ghi humanize_viet/lexicon_ext.txt
Cụm nhập từ Excel nằm riêng ở lexicon_ext.txt (định dạng mức|cụm|cờ|gợi ý), cụm tay viết ở lexicon.py.


## Kiểm tra toàn vẹn và xem chỗ đã đổi
- Khi viết lại, công cụ tự đối chiếu bản gốc và bản mới (số, trích dẫn, tên riêng, phủ định, mức chắc chắn) và in kết quả ra stderr.
- `--diff`: in chỗ đã đổi dạng [-xoá-] {+thêm+}.
- `--verify goc.txt moi.txt [--diff]`: đối chiếu hai file bất kỳ, kể cả bản do người hay mô hình khác viết lại. Thoát với mã 1 nếu có lỗi nặng.

## Kết quả đo điểm AI
| Kho dữ liệu | Bài | AUC |
|---|---|---|
| cuongducle/viet-humanize (tin tức, wiki, văn thường) | 21 AI, 21 người | 0,98 |
| trieuntu/VietAIDetector human_news_60 (Claude, Gemini, GPT so với tin báo) | 60 AI, 60 người | 1,00 |
| 600 bài AI ngẫu nhiên (Gemini, GPT) so với 60 bài báo người viết | 600 AI, 60 người | 1,00 |

Chỉ dùng từ điển cụm (không tính nhịp câu) thì AUC trên bộ VietAIDetector là 0,95. Hai kho đều là tin tức và bài luận phổ thông; chưa đo trên văn hành chính, giáo án, học thuật. AUC cao không có nghĩa là máy dò AI: điểm chỉ đo dấu hiệu bề mặt.

## Chế độ thể loại, kiểm thử bản viết lại, giọng riêng
- `--register chung|email|mxh|hanh-chinh|giao-an|hoc-thuat|phat-bieu`: đổi trọng số nhóm cụm và nhịp câu theo thể loại (xem humanize_viet/modes.py). Hệ số đặt theo kinh nghiệm, chưa đo theo thể loại.
- `python tools/eval_rewrite.py [--outputs DIR]`: chạy 12 ca mẫu trong evals/cases, báo điểm trước và sau, nhịp, tỷ lệ chữ bị đổi, lỗi toàn vẹn. Chấm tay theo evals/phieu-cham.md.
- `--profile-learn bai1 bai2 bai3`: học hồ sơ giọng riêng (lưu ~/.humanize_viet/profile.json, đổi bằng --profile-path). `--profile` khi chấm hoặc viết lại: chỉ ra chỗ lệch giọng.

## Hiệu chỉnh và giảm báo nhầm (tools/calibrate.py)
Lần hiệu chỉnh đầu, trên 475 bài AI và 191 bài người (kho cuongducle và VietAIDetector):
- Các dấu hiệu sau gặp ở văn người nhiều hơn văn AI nên chuyển sang chỉ nhắc, không tính điểm (trừ chế độ hoc-thuat, hanh-chinh): gọi người đọc là "bạn" (AI 7%, người 31%), dấu chấm phẩy (7% và 26%), emoji (0% và 16%), "được ... bởi" (7% và 13%), nhiều câu cùng cách mở (10% và 24%), lạm dụng dấu hai chấm.
- Tắt 6 từ nối đơn lẻ (Tuy nhiên, Ngoài ra, Bên cạnh đó, Hơn nữa, Đặc biệt là, Trong khi đó) vì trúng văn người gần bằng văn AI. Thay bằng luật "từ nối đầu câu dày": từ 3 câu và 25% số câu trở lên mở bằng từ nối (AI 3%, người 0%).
- Kết quả: AUC 0,978 lên 0,986; điểm trung bình bài người 6,4 xuống 4,5; 95% bài AI vượt ngưỡng 18. Phần lớn quyết định rút từ chính kho này nên con số lạc quan; kiểm tra chéo nửa kho cho AUC 0,975.
- Còn bị điểm cao oan: bài mạng xã hội người viết có câu đều nhịp, bài wiki câu dài. Chưa đo trên văn hành chính, giáo án.

