Bảo trì từ điển (chỉ đọc khi người dùng muốn cập nhật từ điển)

- Khi người dùng đưa nhiều văn bản AI (từ 2 trở lên) và muốn bổ sung từ điển: `python -m humanize_viet --learn a.txt b.txt c.txt --baseline nguoi1.txt nguoi2.txt`. Cụm lặp trong ít nhất 2 văn bản AI và không phổ biến ở văn người viết sẽ được thêm.
- Cụm học được tự lên mức theo số văn bản chứa nó: từ 2 là mức 1, từ 5 là mức 2, từ 10 là mức 3. Cụm học tự động chỉ báo lỗi, không bao giờ tự xoá.
- Xem lại: `--list-learned`. Cụm học nhầm (thuật ngữ đúng): `--forget "cụm"`, cụm đó không bị học lại.
- Chạy thường với `--auto-learn`: văn bản điểm từ 60 trở lên được học luôn. Chỉ bật khi chắc đó là văn bản AI.
- Sau khi học, tạo lại tu-khoa.md: `--export-md skill/tu-khoa.md`.
- Đồng bộ bản sao trong skill và sinh lại tu-khoa.md: `python tools/sync_skill.py` (chạy ở thư mục gốc dự án).
- Đo trên kho văn bản có nhãn: `python tools/eval_corpus.py thư_mục_AI thư_mục_người`.
- Nhập từ Excel: `python tools/import_xlsx.py file1.xlsx file2.xlsx --human thư_mục_người`.
- Nhập cụm từ repo cộng đồng đã clone: `python tools/import_repos.py thư_mục_chứa_repo --human thư_mục_người` (ghi humanize_viet/lexicon_repo.txt).
- Kiểm thử bản viết lại: `python tools/eval_rewrite.py` (bản tự động) hoặc `--outputs thư_mục` (bản do mô hình hay người viết lại, cùng tên file với evals/cases). Chấm thêm bằng tay theo evals/phieu-cham.md. Thêm ca mới: tạo evals/cases/NN-ten.txt, dòng đầu `# the-loai: <chế độ>`.
- Hiệu chỉnh trên kho riêng: đặt bài vào evals/kho-rieng/ai/<thể loại> và evals/kho-rieng/nguoi/<thể loại>, chạy `python tools/calibrate.py --ai ... --human ... --register <thể loại> --holdout`. Công cụ báo AUC, bài người bị điểm cao oan, cụm hay trúng văn người; `--apply` ghi đề xuất hạ mức vào humanize_viet/lexicon_override.txt.
