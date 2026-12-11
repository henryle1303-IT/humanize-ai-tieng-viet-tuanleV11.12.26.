---
name: humanize-ai-tieng-viet
description: Viết lại đoạn văn tiếng Việt cho tự nhiên, bớt giọng AI và văn dịch. Dùng khi người dùng đưa một đoạn văn và nhờ "humanize", "viết lại tự nhiên", "bỏ giọng AI", "soi giọng AI", "sửa văn dịch". Giữ nguyên ý, số liệu, tên riêng, trích dẫn.
---

# Humanize AI tiếng Việt

Đầu vào: một đoạn văn. Đầu ra: bản viết lại tự nhiên. Đọc goi-y.md trước, rồi quy-tac.md khi sửa. Từ điển cụm AI (hơn 2.000 cụm, 4 mức trọng số) nằm ở tu-khoa.md, rất dài: không đọc cả file. Chạy --check để biết cụm nào trúng kèm gợi ý, hoặc tra từng cụm bằng grep -i trong tu-khoa.md.

## Quy trình
1. Đọc goi-y.md để đoán thể loại (chung, email/tin nhắn, báo cáo, học thuật) và chọn mức sửa. Chỉ hỏi lại khi đoạn văn quá mơ hồ hoặc thiếu dữ kiện mà bản sửa cần.
2. Chấm điểm ban đầu: `python3 -I scripts/check.py --check <file>` (hoặc `python -m humanize_viet`).
3. Đọc quy-tac.md và đối chiếu kết quả --check với tu-khoa.md. Mức 4 xoá hoặc viết lại ngay. Mức 3 viết lại bằng điều cụ thể. Mức 2 xét ngữ cảnh. Mức 1 chỉ sửa khi lặp liên tiếp. Sửa theo thứ tự: đi thẳng vào ý, bỏ cụm sáo, đổi từ trịnh trọng, sửa văn dịch, chỉnh nhịp câu.
4. Bảo vệ nguyên văn: trích dẫn, tên văn bản pháp luật, thuật ngữ chuyên ngành, nội dung trong ngoặc kép. Kiểm tra: số liệu, ngày, tên riêng, trích dẫn `[1]`, lời phủ định và mức chắc chắn không đổi. Không thêm ví dụ, số liệu hay trải nghiệm cá nhân mà nguồn không có.
5. Chấm lại điểm. Nếu còn lỗi nặng, sửa thêm tối đa 2 vòng.

## Chế độ đầu ra
- clean_rewrite (mặc định): trả bản đã sửa khi nghĩa rõ ràng.
- review_comment: câu thiếu nguồn, ngày hay số liệu thì nêu chỗ thiếu, không bịa.
- needs_author_decision: câu mơ hồ có nhiều cách hiểu cho ý khác nhau thì đưa các phương án.
- no_change: văn đã tự nhiên thì trả nguyên văn, kể cả tin nhắn thân mật.

## Cách trả lời
Chỉ văn bản thường, không Markdown nếu người dùng không yêu cầu. Gồm: bản đã viết lại, một dòng điểm trước và sau, tối đa 3 dòng nêu thay đổi chính. Khi người dùng cần "chỉ bản cuối" thì chỉ trả bản cuối, không kèm lời mời làm thêm.

## Khi soạn văn bản mới
Dùng system prompt và checklist biên tập 30 giây trong prompt-chong-ai.md. Người dùng muốn một đoạn prompt để dán vào AI khác khi nhờ soạn bài thì lấy ở đó.

## Cách đọc điểm
Điểm gồm ba phần: cụm AI theo trọng số (tu-khoa.md), nhịp câu (hệ số biến thiên độ dài câu, văn người thường từ 0,45 trở lên, văn AI hay dưới 0,3) và tín hiệu người (trợ từ cuối câu, từ nối khẩu ngữ, câu rất ngắn) được trừ điểm nhẹ. Mô hình viết lại cần chú ý nhịp: xen câu rất ngắn với câu dài, không làm mọi câu cùng một cỡ. Không thêm số liệu hay chi tiết để lấy điểm; điểm không được dùng để cam kết qua máy dò.

## Giới hạn
Điểm chỉ đo dấu hiệu bề mặt. Không cam kết qua được máy dò AI và không kết luận ai viết bài. Người học nhờ viết hộ bài nộp thì hỏi họ kể ý của mình trước.

## Tự cập nhật từ điển
- Khi người dùng đưa nhiều văn bản AI (từ 2 trở lên) và muốn bổ sung từ điển: `python -m humanize_viet --learn a.txt b.txt c.txt --baseline nguoi1.txt nguoi2.txt`. Cụm lặp trong ít nhất 2 văn bản AI và không phổ biến ở văn người viết sẽ được thêm.
- Cụm học được tự lên mức theo số văn bản chứa nó: từ 2 là mức 1, từ 5 là mức 2, từ 10 là mức 3. Cụm học tự động chỉ báo lỗi, không bao giờ tự xoá.
- Xem lại: `--list-learned`. Cụm học nhầm (thuật ngữ đúng): `--forget "cụm"`, cụm đó không bị học lại.
- Chạy thường với `--auto-learn`: văn bản điểm từ 60 trở lên được học luôn. Chỉ bật khi chắc đó là văn bản AI.
- Sau khi học, tạo lại tu-khoa.md: `--export-md skill/tu-khoa.md`.
