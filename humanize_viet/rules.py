"""Luật viết lại tiếng Việt: (mẫu regex, thay thế). Mẫu không phân biệt hoa thường."""

# Cụm mở đầu/đệm sáo rỗng: xoá hẳn
DELETE = [
    r"trong bối cảnh (hiện nay|ngày nay|hiện đại)\s*,?",
    r"trong thế giới (ngày nay|hiện đại|số)\s*,?",
    r"trong thời đại (số|công nghệ|4\.0)( ngày nay)?\s*,?",
    r"không thể phủ nhận (rằng|là)?\s*,?",
    r"có thể nói (rằng|là)?\s*,?",
    r"điều (đáng chú ý|quan trọng) là( rằng)?\s*,?",
    r"đáng chú ý( là)?\s*,",
    r"cần lưu ý (rằng|là)\s*,?",
    r"hãy cùng (khám phá|tìm hiểu|đi sâu vào)[^.!?\n]*[.!?]?",
    r"như chúng ta (đều )?biết\s*,?",
    r"nhìn chung\s*,",
    r"chắc chắn rồi\s*[!,.]?",
    r"câu hỏi (của bạn )?rất hay\s*[!,.]?",
    r"bạn hoàn toàn đúng (khi|rằng)[^,.]*,?",
    r"thành thật mà nói\s*,?",
    r"thú thực\s*,?",
    r"xét cho cùng\s*,?",
    r"về bản chất\s*,?",
    r"vấn đề cốt lõi (thực chất )?nằm ở chỗ( là)?\s*",
    r"ở một mức độ nhất định\s*,?",
    r"tiến hành thực hiện\s+",
    r"thực hiện việc\s+",
    r"tiến hành\s+(?=(kiểm tra|phân tích|đánh giá|xem xét|thử nghiệm|triển khai|cài đặt))",
]

# Câu đóng/mở kiểu chatbot: xoá cả câu
DELETE_SENTENCE = [
    r"hy vọng (rằng )?(bài viết|thông tin|nội dung)[^.!?\n]*[.!?]",
    r"nếu bạn (có|còn) (bất kỳ )?(câu hỏi|thắc mắc)[^.!?\n]*[.!?]",
    r"hãy (để lại bình luận|liên hệ với chúng tôi)[^.!?\n]*[.!?]",
    r"cảm ơn bạn đã (đọc|theo dõi)[^.!?\n]*[.!?]",
    r"tôi là (một )?(mô hình|trợ lý) (ngôn ngữ|ai)[^.!?\n]*[.!?]",
]

# Thay thế trực tiếp
REPLACE = [
    (r"đóng vai trò là", "là"),
    (r"được xem là", "là"),
    (r"nhằm mục đích để", "để"),
    (r"do bởi vì", "vì"),
    (r"bức tranh toàn cảnh", "tình hình chung"),
    (r"đi sâu vào", "xem kỹ"),
    (r"nâng tầm", "cải thiện"),
    (r"chiếc chìa khóa", "yếu tố"),
    (r"nền tảng vững chắc", "nền tảng"),
    (r"phần nào\s+", ""),
    (r"khá là", "khá"),
    (r"đóng (một )?vai trò (then chốt|quan trọng|cốt lõi|thiết yếu)", "rất quan trọng"),
    (r"đóng (một )?vai trò", "có vai trò"),
    (r"nhằm mục đích", "để"),
    (r"với mục đích", "để"),
    (r"một cách (\w+)", r"\1"),
    (r"đã và đang", "đang"),
    (r"một loạt các", "nhiều"),
    (r"nhiều các", "nhiều"),
    (r"những các", "những"),
    (r"đa dạng và phong phú", "đa dạng"),
    (r"phong phú và đa dạng", "đa dạng"),
    (r"vô cùng", "rất"),
    (r"hết sức", "rất"),
    (r"sử dụng", "dùng"),
    (r"tận dụng tối đa", "tận dụng"),
    (r"có khả năng", "có thể"),
    (r"thông qua việc", "bằng cách"),
    (r"tuy nhiên, điều (quan trọng )?(cần lưu ý )?là", "Tuy nhiên,"),
    (r"đi sâu vào chi tiết", "xem chi tiết"),
    (r"điều này cho thấy", "Vậy nên"),
    (r"điều này có nghĩa là", "tức là"),
    (r"\s+—\s+", ", "),
    (r"\s+–\s+", ", "),
]

# Chỉ phát hiện để chấm điểm (không tự sửa vì dễ sai nghĩa)
DETECT = [
    (r"\b(được|bị) [\w ]{1,25}? bởi\b", "câu bị động kiểu dịch ('được ... bởi')"),
    (r"\bmột cách\b", "văn dịch 'một cách'"),
    (r"\bviệc [\w]+", "danh hoá bằng 'việc'"),
    (r"—", "dấu gạch dài (em dash)"),
    (r";", "dấu chấm phẩy trong văn xuôi"),
    (r"\bbạn\b", "gọi người đọc là 'bạn' (văn học thuật/báo cáo nên bỏ)"),
    (r"\b(chứ không|thay vì)\b", "phủ định đối lập (đếm, >2 lần/đoạn là lỗi)"),
    (r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", "emoji"),
    (r"\*\*[^*]+\*\*", "in đậm rải rác"),
]
