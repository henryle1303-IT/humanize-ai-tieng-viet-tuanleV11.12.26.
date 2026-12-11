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
    (r"tuy nhiên, điều quan trọng là", "Tuy nhiên,"),
    (r"điều này cho thấy", "Vậy nên"),
    (r"điều này có nghĩa là", "tức là"),
    (r"bên cạnh đó,", "Ngoài ra,"),
    (r"hơn nữa,", "Ngoài ra,"),
    (r"\s+—\s+", ", "),
    (r"\s+–\s+", ", "),
]

# Chỉ phát hiện để chấm điểm (không tự sửa vì dễ sai nghĩa)
DETECT = [
    (r"\bbên cạnh đó\b", "lặp từ nối 'bên cạnh đó'"),
    (r"\bngoài ra\b", "lặp từ nối 'ngoài ra'"),
    (r"\bhơn nữa\b", "lặp từ nối 'hơn nữa'"),
    (r"\bdo đó\b", "lặp từ nối 'do đó'"),
    (r"\b(được|bị) [\w ]{1,25}? bởi\b", "câu bị động kiểu dịch ('được ... bởi')"),
    (r"\bmột cách\b", "văn dịch 'một cách'"),
    (r"\bviệc [\w]+", "danh hoá bằng 'việc'"),
    (r"\bkhông chỉ\b[^.!?]{0,80}\bmà còn\b", "khuôn 'không chỉ... mà còn'"),
    (r"\bkhông những\b[^.!?]{0,80}\bmà còn\b", "khuôn 'không những... mà còn'"),
    (r"\btrong bối cảnh\b", "sáo 'trong bối cảnh'"),
    (r"\bđóng vai trò\b", "sáo 'đóng vai trò'"),
    (r"\bkhông thể phủ nhận\b", "sáo 'không thể phủ nhận'"),
    (r"\bmang lại\b", "'mang lại' dùng nhiều"),
    (r"\bgóp phần\b", "'góp phần' dùng nhiều"),
    (r"\btóm lại\b", "'tóm lại' kết bài khuôn mẫu"),
    (r"\bhành trình\b", "ẩn dụ 'hành trình'"),
    (r"\bbức tranh\b", "ẩn dụ 'bức tranh'"),
    (r"\btoàn diện\b", "sáo 'toàn diện'"),
    (r"\bđột phá\b", "sáo 'đột phá'"),
    (r"\btối ưu\b", "sáo 'tối ưu'"),
    (r"—", "dấu gạch dài (em dash)"),
]
