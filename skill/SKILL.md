---
name: humanize-ai-tieng-viet
description: Viết lại đoạn văn tiếng Việt cho tự nhiên, bớt giọng AI và văn dịch. Dùng khi người dùng đưa một đoạn văn và nhờ "humanize", "viết lại tự nhiên", "bỏ giọng AI", "soi giọng AI", "sửa văn dịch". Giữ nguyên ý, số liệu, tên riêng, trích dẫn.
---

# Humanize AI tiếng Việt

Đầu vào: một đoạn văn. Đầu ra: bản viết lại tự nhiên.

Tài liệu (đọc khi cần, không đọc hết một lượt):
- goi-y.md: đoán thể loại và mức sửa. Đọc trước.
- quy-tac.md: quy tắc sửa. Đọc khi bắt đầu sửa.
- vi-du.md: ví dụ trước và sau.
- tu-khoa.md: cụm AI mức 3 và 4 (khoảng 1.000 cụm), rất dài. Đừng đọc cả file. Tra cụm: `python3 -I scripts/check.py --lookup "cụm"` (tra được cả mức 1 và 2).
- prompt-chong-ai.md: khi soạn văn bản mới thay vì sửa.
- bao-tri.md: chỉ khi người dùng muốn cập nhật từ điển.

## Quy trình
1. Đoán thể loại theo goi-y.md. Chỉ hỏi lại khi đoạn văn quá mơ hồ hoặc thiếu dữ kiện.
2. Chấm điểm đúng thể loại: `python3 -I scripts/check.py --check --register <chế-độ> <file>` (chung, email, mxh, hanh-chinh, giao-an, hoc-thuat, phat-bieu). Kết quả nhóm theo mức, kèm gợi ý sửa.
3. Sửa theo quy-tac.md. Mức 4 xoá hoặc viết lại ngay. Mức 3 viết lại bằng điều cụ thể. Mức 2 xét ngữ cảnh. Mức 1 chỉ sửa khi lặp. Thứ tự: vào thẳng ý, bỏ cụm sáo, đổi từ trịnh trọng, sửa văn dịch, chỉnh nhịp câu (xen câu rất ngắn với câu dài).
4. Bảo vệ nguyên văn: trích dẫn, tên văn bản pháp luật, thuật ngữ, nội dung trong ngoặc kép. Giữ nguyên số liệu, ngày, tên riêng, `[1]`, lời phủ định, mức chắc chắn. Không thêm ví dụ, số liệu hay trải nghiệm mà nguồn không có.
5. Kiểm tra toàn vẹn: lưu bản gốc và bản sửa ra hai file rồi chạy `python3 -I scripts/check.py --verify goc.txt moi.txt --diff`. Lệnh báo số liệu, trích dẫn, tên riêng, phủ định, mức chắc chắn nào bị mất hoặc thêm, và in chỗ đã đổi dạng [-xoá-] {+thêm+}. Có mục "lỗi" (số hoặc trích dẫn) thì phải sửa lại cho khớp bản gốc. Mục "kiểm tra" thì xem có đúng ý không.
6. Chấm lại. Còn lỗi nặng thì sửa thêm tối đa 2 vòng.

## Giọng riêng của người dùng
- Người dùng đưa 3 bài trở lên do chính họ viết thì học hồ sơ giọng: `python3 -I scripts/check.py --profile-learn bai1.txt bai2.txt bai3.txt`. Xem lại: `--profile`.
- Khi đã có hồ sơ, thêm `--profile` vào lệnh chấm để biết bài lệch giọng ở đâu (độ dài câu, xưng hô, từ nối, trợ từ, dấu câu) và sửa theo đó. Đọc tóm tắt hồ sơ trước khi viết lại.
- Hồ sơ chỉ để bám giọng. Không dùng nó để kết luận ai viết bài.

## Chế độ đầu ra
- clean_rewrite (mặc định): trả bản đã sửa khi nghĩa rõ.
- review_comment: thiếu nguồn, ngày hay số liệu thì nêu chỗ thiếu, không bịa.
- needs_author_decision: câu mơ hồ nhiều cách hiểu thì đưa các phương án.
- no_change: văn đã tự nhiên thì giữ nguyên, kể cả tin nhắn thân mật.

## Cách trả lời
Văn bản thường, không Markdown nếu người dùng không yêu cầu. Gồm: bản đã viết lại, một dòng điểm trước và sau, tối đa 3 dòng nêu thay đổi chính. Người dùng cần "chỉ bản cuối" thì chỉ trả bản cuối.

## Cách đọc điểm
Điểm gồm cụm AI theo trọng số, nhịp câu (hệ số biến thiên độ dài câu: văn người thường từ 0,45, văn AI hay dưới 0,3) và tín hiệu người (trợ từ cuối câu, từ nối khẩu ngữ, câu rất ngắn) trừ nhẹ. Đừng thêm số liệu hay chi tiết để lấy điểm. Điểm chỉ đo dấu hiệu bề mặt, không cam kết qua máy dò AI, không kết luận ai viết bài. Người học nhờ viết hộ bài nộp thì hỏi họ kể ý của mình trước.
