Nguồn tham khảo cho từ điển cụm AI

Một số cụm và mẫu cấu trúc trong humanize_viet/lexicon.py được chọn lọc, viết lại và gán mức riêng sau khi đối chiếu với danh mục của các dự án mã nguồn mở sau (chỉ lấy ý tưởng về cụm, không sao chép mã):

- phongptn93/vi-humanizer, giấy phép MIT, Copyright (c) 2026 Phong Pham. Danh mục dấu hiệu văn mẫu src/patterns.js.
- cuongducle/viet-humanize, giấy phép MIT, Copyright (c) 2026 cuongducle. Máy quét scripts/vi_scan.py và references/patterns-full.md.
- chehdung94/ai-writing-patterns, giấy phép Apache-2.0. references/ai-patterns-catalog.md.
- kkhanh-kas/humanizer-VietAcademic, giấy phép MIT. Bộ 41 mẫu của văn học thuật.
- anhnx000/viet-nhu-nguoi, giấy phép MIT, giữ liên kết ghi công.
- longhang2004/vietnamese-humanizer, giấy phép MIT. patterns/humanizer.yml.
- andyluu98/vn-humanize, giấy phép MIT. references/cac-mau-dau-vet-ai.md, scripts/quet-dau-vet.py.
- elderblack/humanizer-vietnam, giấy phép MIT.
- haunguyendev/humanizer-vi, giấy phép MIT.
- trhlow/human-docs, giấy phép MIT. skills/humanize-writing.
- finolabs/vietnamizer, giấy phép MIT.

Ý tưởng đo nhịp câu, trợ từ cuối câu và từ nối khẩu ngữ lấy từ scripts/vi_scan.py của cuongducle/viet-humanize (MIT); ngưỡng và trọng số do dự án này tự đặt sau khi đo.

Từ điển bổ sung do người dùng cung cấp dưới dạng 3 file Excel (tu_dien_2000_cum_tu_AI_tieng_viet.xlsx: 2.000 mục về phát biểu và văn nói, nhóm 46-70; tu_dien_van_phong_AI_bo_sung.xlsx: 1.000 mục, 20 nhóm; tu_dien_1000_cum_tu_AI_tieng_viet.xlsx: 1.000 mục kèm cách thay thế). Đã nhập qua tools/import_xlsx.py với các bước bỏ trùng, hạ mức nhóm chưa hiệu chỉnh và nhóm chuyên ngành, loại cụm xuất hiện trong văn người viết.

Repo cộng đồng nhập thêm (chỉ đọc như dữ liệu, không chạy mã), qua tools/import_repos.py:
- huuan26/vn-avoid-ai-writing (MIT): các mảng cụm dấu hiệu AI trong detector/patterns-vi.js.
- torintran/thoi-hon-van (MIT): cụm trong các quy tắc ai_vocab, ai_cadence, chatbot_leftover, translationese.
Chỉ tóm ý nguyên tắc, không chép nội dung, từ: AnhTuan2111/vina-me (MIT), HoangDuong-FinX/viet-voice (MIT), sandevastated/viet-tu-nhien (MIT). Các nguyên tắc này nằm ở mục J trong skill/quy-tac.md.
- mahiepit/ChuotVan (MIT): cụm trong các luật rules.mjs (trừ nhóm định dạng và nhịp).
- dannybosie/slop-lint (MIT): danh sách phrases trong rules/vi.ts.
- SuperGrads/claude-skill (MIT): chỉ tóm ý, nằm ở mục K trong skill/quy-tac.md.
Dữ liệu đo (chỉ dùng để đánh giá trong phiên, không đưa vào repo): trieuntu/VietAIDetector (MIT), benchmark human_news_60 và hai bộ 5.000 bài AI.

