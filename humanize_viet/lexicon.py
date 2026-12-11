"""Từ điển cụm AI, chia nhóm và 4 mức trọng số.

Mỗi dòng: mức|cụm[|d]
  mức 4 = ưu tiên loại bỏ (10 điểm)   mức 3 = ưu tiên viết lại (7 điểm)
  mức 2 = kiểm tra ngữ cảnh (4 điểm)  mức 1 = kiểm tra tần suất (1 điểm/lần, chỉ tính khi lặp từ 2 lần)
  cờ d  = có thể tự xoá khi đứng đầu câu (cụm dẫn, xoá không mất ý)
Dấu ... trong cụm khớp với một đoạn chữ bất kỳ (tối đa 40 ký tự). [từ] trong ngoặc vuông là từ tuỳ chọn.
"""

GOI_Y = {
    "mở đầu sáo": "Bỏ câu dẫn, vào thẳng ý chính hoặc nêu mốc cụ thể (năm, số liệu, sự kiện).",
    "từ nối máy móc": "Giữ khi thật sự chuyển ý. Nối ý bằng quan hệ nhân quả hoặc đổi từ nối, đừng mở nhiều câu liên tiếp bằng cùng một từ.",
    "cường điệu": "Thay tính từ bằng việc cụ thể: số liệu, tên đơn vị, kết quả đo được.",
    "hành chính chung chung": "Nêu việc cụ thể: ai làm, làm gì, trước hạn nào, đo bằng gì.",
    "báo cáo khoa học": "Nêu thẳng phát hiện kèm số liệu và nguồn. Đừng mở bằng 'cho thấy rằng', 'có thể nhận định rằng'.",
    "khẩu hiệu": "Bỏ khẩu hiệu. Nếu cần giữ thì nói điều bạn thật sự làm.",
    "kết luận lặp": "Chỉ kết luận khi có ý mới hoặc việc cần làm. Không nhắc lại những gì vừa nói.",
    "dịch máy từ tiếng Anh": "Nói thẳng quan hệ bằng từ thường: giải quyết, khai thác, thu hẹp, giúp.",
    "ẩn dụ dịch thẳng": "Ẩn dụ mượn nguyên từ tiếng Anh. Nói thẳng điều xảy ra, nếu cần ví von thì chọn hình ảnh quen với người Việt.",
    "chủ ngữ vô tri làm hành động của người": "Để người viết hoặc người dùng làm chủ ngữ: 'Bài này trình bày...', 'Bạn có thể...'. Bỏ câu nói về chính bài viết.",
    "sáo kinh doanh và truyền thông": "Nêu việc cụ thể đã làm, số liệu, ví dụ thay cho khẩu hiệu.",
    "câu dẫn kiểu chatbot": "Bỏ câu dẫn, đưa nội dung vào thẳng.",
    "tóm tắt kiểu NotebookLM": "Nói thẳng nguồn nói gì, kèm số liệu hoặc tên nguồn. Bỏ lời dẫn về tài liệu, thay 'đi sâu vào' bằng 'trình bày', 'phân tích'.",
    "sáo mượn uy tín": "Nêu tên nguồn, năm, số liệu thay cho 'chuyên gia cho rằng'. Không có nguồn thì bỏ câu.",
}

TEXT = """
# mở đầu sáo
4|Trong bối cảnh hiện nay
3|Trong bối cảnh ngày càng phát triển|d
4|Trong thời đại công nghệ số|d
4|Trong thời đại ngày nay|d
4|Trong kỷ nguyên số hóa|d
3|Trước những biến động không ngừng
3|Với sự phát triển mạnh mẽ của
3|Với tốc độ phát triển chóng mặt
3|Cùng với sự phát triển của
4|Không thể phủ nhận rằng
3|Không thể không nhắc đến
3|Có một thực tế rằng|d
3|Một điều dễ nhận thấy là|d
4|Như chúng ta đã biết|d
4|Hơn bao giờ hết|d
3|Chưa bao giờ ... lại ... như hiện nay
3|Từ lâu đã được xem là
3|Trong xu thế hội nhập và phát triển|d
# từ nối máy móc
1|Bên cạnh đó
1|Ngoài ra
1|Hơn nữa
1|Đồng thời
1|Mặt khác
1|Tuy nhiên
2|Song song với đó
2|Cùng với đó
2|Không [chỉ] dừng lại ở đó
2|Không chỉ vậy
1|Đặc biệt là
2|Đáng chú ý là
2|Đáng nói hơn
2|Một điểm đáng lưu ý là
2|Cần phải nhấn mạnh rằng
2|Điều đáng quan tâm là
2|Xét trên phương diện
2|Dưới góc độ
2|Trên một phương diện khác
3|Tiếp nối những nội dung trên
3|Từ những phân tích nêu trên
# cường điệu
3|Đóng vai trò vô cùng quan trọng
3|Đóng vai trò then chốt
3|Giữ vai trò thiết yếu
3|Có ý nghĩa hết sức quan trọng
3|Mang ý nghĩa sâu sắc
3|Có giá trị to lớn
3|Mang tính đột phá
3|Tạo bước đột phá mạnh mẽ
3|Tạo bước ngoặt quan trọng
3|Tạo dấu ấn sâu đậm
3|Mở ra một chương mới
3|Mở ra nhiều cơ hội mới
3|Đặt nền móng vững chắc
3|Tạo tiền đề vững chắc
3|Khẳng định vị thế tiên phong
3|Nâng cao vị thế trên trường quốc tế
3|Kiến tạo giá trị bền vững
3|Thúc đẩy sự phát triển vượt bậc
3|Mang lại những giá trị thiết thực
3|Tạo động lực mạnh mẽ
3|Đáp ứng một cách tối ưu
3|Đạt được những thành tựu đáng kể
# hành chính chung chung
2|Nâng cao chất lượng toàn diện
2|Nâng cao hiệu quả hoạt động
2|Tăng cường công tác quản lý
2|Đẩy mạnh công tác triển khai
2|Tăng cường sự phối hợp
2|Phát huy tối đa tiềm năng
2|Phát huy những kết quả đạt được
2|Khắc phục những tồn tại, hạn chế
2|Hoàn thiện cơ chế, chính sách
2|Đổi mới một cách toàn diện
2|Triển khai đồng bộ các giải pháp
2|Thực hiện một cách hiệu quả
2|Đảm bảo tính đồng bộ và nhất quán
2|Đảm bảo tính khả thi và bền vững
2|Đáp ứng yêu cầu thực tiễn
2|Đáp ứng nhu cầu ngày càng cao
2|Phù hợp với xu thế phát triển
2|Hướng tới sự phát triển bền vững
2|Từng bước hoàn thiện
2|Không ngừng cải thiện
2|Góp phần nâng cao chất lượng
2|Tạo điều kiện thuận lợi
2|Huy động tối đa các nguồn lực
2|Tối ưu hóa nguồn lực hiện có
# báo cáo khoa học
2|Kết quả nghiên cứu cho thấy rằng
2|Qua quá trình nghiên cứu có thể thấy
2|Qua phân tích có thể nhận thấy rằng
2|Điều này cho thấy rằng
2|Điều này phản ánh rằng
2|Điều này minh chứng cho
2|Điều này khẳng định rằng
2|Có thể nhận định rằng
2|Có thể khẳng định rằng
2|Có thể đánh giá rằng
2|Nhìn chung đã đáp ứng tốt
2|Đã có những chuyển biến tích cực
2|Đã đạt được những kết quả nhất định
2|Đã đạt được những kết quả đáng ghi nhận
2|Đã thể hiện sự quan tâm đúng mức
2|Được triển khai một cách bài bản
2|Được thực hiện một cách có hệ thống
2|Mang lại những kết quả khả quan
3|Tuy nhiên, vẫn còn một số hạn chế nhất định
2|Vẫn còn dư địa để cải thiện
2|Cần tiếp tục phát huy
2|Cần được quan tâm hơn nữa
2|Cần có những giải pháp phù hợp
2|Cần tiếp tục nghiên cứu và hoàn thiện
2|Cần có sự đầu tư đúng mức
# khẩu hiệu
3|Kiến tạo tương lai
3|Kiến tạo hệ sinh thái
3|Lan tỏa giá trị tích cực
3|Chạm đến thành công
3|Chạm tới những tầm cao mới
3|Vươn mình mạnh mẽ
3|Bứt phá giới hạn
3|Dẫn đầu xu thế
3|Định hình tương lai
3|Khơi nguồn sáng tạo
3|Khơi dậy tiềm năng
3|Chắp cánh ước mơ
3|Hiện thực hóa khát vọng
3|Đồng hành trên hành trình phát triển
3|Hành trình chinh phục tri thức
3|Hành trình kiến tạo giá trị
3|Hành trình đầy cảm hứng
3|Tạo nên sự khác biệt
3|Vươn tới những chân trời mới
3|Mở ra cánh cửa tương lai
3|Truyền cảm hứng và lan tỏa
# kết luận lặp
1|Tóm lại
1|Nhìn chung
2|Tựu trung lại
2|Tổng kết lại
2|Có thể thấy rằng|d
2|Có thể nói rằng
3|Từ đó có thể khẳng định
3|Qua những phân tích trên|d
3|Từ những phân tích trên có thể thấy|d
3|Từ những nội dung đã trình bày|d
3|Tất cả những yếu tố trên cho thấy|d
3|Những điều trên đã khẳng định
3|Một lần nữa khẳng định rằng
3|Đây chính là chìa khóa để
3|Đây là nền tảng quan trọng để
3|Đây là một bước đi quan trọng
3|Đây không chỉ là mục tiêu mà còn là
3|Qua đó góp phần xây dựng
3|Hướng đến một tương lai tốt đẹp hơn
# dịch máy từ tiếng Anh
4|Điều hướng sự phức tạp
4|Điều hướng những thách thức
4|Khai mở tiềm năng
4|Khai phóng sức mạnh
4|Mở khóa tiềm năng
3|Tận dụng sức mạnh của
3|Khai thác sức mạnh của
3|Định hình bối cảnh
3|Định hình lại cách thức
3|Thu hẹp khoảng cách giữa
3|Bắc cầu giữa
3|Nuôi dưỡng văn hóa đổi mới
3|Nuôi dưỡng tư duy sáng tạo
3|Trao quyền cho cá nhân
3|Thúc đẩy sự chuyển đổi mang tính hệ thống
3|Một minh chứng sống động cho
4|Một bức tranh đa chiều
4|Một bức tranh toàn cảnh
3|Một cách tiếp cận mang tính chuyển đổi
3|Một hệ sinh thái năng động
3|Đi sâu vào những khía cạnh
3|Ở trung tâm của sự chuyển đổi
# mở đầu sáo
4|Trong thế giới hiện đại không ngừng biến đổi|d
3|Trong thế giới ngày càng|d
3|Có một thực tế là|d
3|Tuy nhiên, điều quan trọng cần lưu ý là
# từ nối máy móc
1|Hơn thế nữa
# kết luận lặp
4|Cuối cùng nhưng không kém phần quan trọng|d
2|Hãy nhớ rằng
2|Nói tóm lại
2|Tóm gọn lại
# ẩn dụ dịch thẳng
4|Một bức tranh đa sắc màu
3|Một con dao hai lưỡi
3|Đứng trước ngã ba đường
3|Đóng vai trò như một cầu nối
3|Chiếc cầu nối
3|Kim chỉ nam cho
3|Là minh chứng rõ nét
3|Đánh dấu [một] bước ngoặt
2|Một bước tiến lớn
3|Mở ra những cơ hội vô tận
3|Tiềm năng vô hạn
# chủ ngữ vô tri làm hành động của người
3|Điều này nhấn mạnh tầm quan trọng của
3|Bài viết này sẽ đi sâu vào
3|Công cụ này cho phép bạn
3|Điều này làm nổi bật
2|Bài viết này sẽ
# sáo kinh doanh và truyền thông
3|Đưa ... lên một tầm cao mới
3|Tạo ra giá trị thực sự
2|Giá trị cốt lõi
2|Tư duy chiến lược
2|Tầm nhìn dài hạn
3|Biến thách thức thành cơ hội
4|Yếu tố thay đổi cuộc chơi
3|Đi sâu vào chi tiết
4|Điều hướng sự nghiệp
3|Hành trình mua sắm
3|Hành trình đọc sách
2|Góp phần không nhỏ vào
2|Ngày càng trở nên quan trọng
2|Đóng góp tích cực
# câu dẫn kiểu chatbot
3|Dưới đây là
3|Sau đây là
3|Hãy cùng nhau
# câu dẫn kiểu chatbot
3|Tôi rất vui được hỗ trợ
3|Rất vui được giúp
3|Tất nhiên rồi
3|Đây là một câu hỏi hay
3|Đừng ngần ngại
3|Hãy cùng tìm hiểu
3|Hãy cho tôi biết nếu
3|Chúc bạn một ngày tốt lành
3|Bạn có cần tôi hỗ trợ gì thêm không
3|Đúng như bạn nói
3|Hỏi hay quá
3|Xin lỗi vì sự nhầm lẫn
3|Tôi xin lỗi nếu
3|Hãy nghĩ mà xem
3|Hãy đọc lại câu này
# mở đầu sáo
3|Không thể bàn cãi
3|Không thể chối cãi
3|Ai cũng biết rằng|d
2|Hiển nhiên là
3|Kỷ nguyên số
3|Thời đại 4.0
2|Cuộc cách mạng công nghiệp
2|Với sự ra đời của
3|Bao gồm nhưng không giới hạn
# cường điệu
3|Bức tranh tổng thể
3|Hành trình chuyển đổi
4|Chìa khóa vàng
3|Chìa khóa thành công
3|Giải pháp đột phá
3|Mở ra kỷ nguyên
3|Trải nghiệm vượt trội
3|Trải nghiệm liền mạch
3|Mang lại giá trị
3|Mang đến giá trị
3|Mang lại lợi ích
3|Mang đến trải nghiệm
3|Mang lại trải nghiệm
2|Mang lại hiệu quả
3|Di sản lâu đời
3|Tầm nhìn chiến lược
3|Tọa lạc tại
3|Giàu bản sắc văn hóa
3|Sở hữu đội ngũ
3|Là yếu tố then chốt
3|Thách thức và cơ hội
3|Bên cạnh những thành tựu
3|Tuy nhiên, với nỗ lực
3|Mặc dù ... vẫn đối mặt với thách thức
2|Thực sự rất
# hành chính chung chung
2|Tiến hành việc
2|Thực hiện công tác
2|Tiến hành công tác
2|Thực hiện hoạt động
2|Được triển khai thực hiện
2|Giúp bạn dễ dàng
2|Giúp người dùng dễ dàng
2|Cho phép người dùng
# từ nối máy móc
1|Thêm vào đó
1|Do vậy
1|Bởi vậy
1|Chung quy lại
1|Về cơ bản
# sáo mượn uy tín
3|Chuyên gia cho rằng
3|Các nhà nghiên cứu chỉ ra
3|Báo cáo ngành chỉ ra
2|Được coi là
3|Hiện diện như một
2|Một cách nào đó
# câu dẫn kiểu chatbot
3|Bạn đã bao giờ tự hỏi
3|Bạn đã đến đúng nơi
3|Hãy bắt đầu ngay hôm nay
3|Hãy luôn ghi nhớ rằng
3|Hãy luôn nhớ rằng
3|Hãy thử nghĩ xem
2|Hãy suy ngẫm
2|Hãy chắc chắn rằng bạn
3|Cảm ơn bạn đã góp ý
3|Bạn có muốn tôi
3|Hãy đọc lại câu đó một lần nữa
3|Hãy cùng khám phá
4|Với tư cách là một mô hình AI
3|Giới hạn kiến thức
2|Trong bài viết này
3|Trong bài này mình sẽ
3|Bài viết này được chia thành ba phần
2|Bảng dưới đây cho thấy
2|Bảng dưới đây so sánh
2|Phần này được tổ chức theo
2|Phần này được tổng hợp từ
# mở đầu sáo
4|Trong thời đại số ngày nay|d
4|Trong bối cảnh không ngừng phát triển|d
3|Kỷ nguyên mới
3|Giữa một thế giới vội vã
3|Đây là lý do tại sao
3|Đây mới chỉ là khởi đầu
3|Thời gian sẽ trả lời
3|Tương lai nằm trong tay chúng ta
3|Tương lai thuộc về
3|Tương lai tươi sáng
3|Tương lai đầy hứa hẹn
3|Không bao giờ là quá muộn
3|Hành trình phía trước còn dài
# cường điệu
4|Chìa khóa của mọi thành công
3|Đó chính là chìa khóa
3|Tiềm năng to lớn
3|Tác động có ý nghĩa
3|Bài học quý báu
2|Lòng biết ơn sâu sắc
3|Vùng đất trù phú
3|Vị trí đắc địa
4|Lựa chọn hoàn hảo cho mọi nhu cầu
3|Sự lựa chọn hoàn hảo
3|Một kiệt tác thực sự
2|Trải nghiệm tuyệt vời
2|Kết quả ấn tượng
3|Tự hào sở hữu
3|Cam kết mang đến
3|Nằm giữa lòng
3|Chạm tới cốt lõi
3|Làm nên sự khác biệt
3|Mang lại nhiều giá trị tinh thần
3|Đứng như một biểu tượng của
3|Mang trong mình
3|Siêu năng lực
3|Làm mưa làm gió
3|Xứng đáng từng đồng
2|Để lại dấu ấn
3|Bước ngoặt lịch sử
2|Thay đổi mọi thứ
3|Điều này thay đổi tất cả
3|Điều đó nói lên tất cả
3|Điều đó thật đáng suy ngẫm
3|Sự thật tàn khốc
3|Điều điên rồ nhất là
3|Vừa là cơ hội vừa là thách thức
3|Thách thức và triển vọng
2|Giải thưởng và ghi nhận
3|Được công nhận rộng rãi
3|Được đông đảo người dùng tin dùng
3|Được nhiều báo chí đưa tin
# sáo kinh doanh và truyền thông
4|Dữ liệu là dầu mỏ mới
3|Con số biết nói
3|Con số không biết nói dối
2|Số liệu nói lên
3|Kết quả tự nói lên tất cả
3|Dữ liệu lên tiếng
# sáo mượn uy tín
2|Nhiều chuyên gia
3|Nhiều nghiên cứu chỉ ra
2|Nhiều ý kiến cho rằng
3|Giới quan sát
3|Giới phân tích
2|Một nghiên cứu khác cho thấy
# báo cáo khoa học
2|Cần nghiên cứu thêm
2|Cần có thêm nghiên cứu
2|Cần thêm nghiên cứu
2|Cần được nghiên cứu thêm
2|Chưa có nhiều thông tin
2|Chưa được công bố rộng rãi
2|Dựa trên thông tin hiện có
2|Thông tin cụ thể còn hạn chế
2|Tính đến thời điểm
2|Có mối liên hệ mật thiết
2|Có mối liên hệ với
3|Tùy thuộc vào nhiều yếu tố
3|Có ưu và nhược điểm riêng
3|Đều có ưu và nhược điểm
3|Cả hai đều có giá trị riêng
2|Phản ánh xu hướng
2|Kết quả mang lại
# kết luận lặp
2|Suy cho cùng
2|Xét cho cùng
2|Về bản chất
3|Như chúng ta có thể thấy
3|Như vậy có thể thấy
2|Như đã trình bày ở trên
2|Phải thừa nhận rằng
4|Không thể phủ nhận thực tế rằng
2|Điều quan trọng là
2|Điều đáng nói là
2|Cần lưu ý rằng
2|Cần nói rõ là
3|Điều này cho thấy tầm quan trọng của
2|Điều này quan trọng
2|Điều mình muốn nói là
2|Mình chỉ muốn nói
2|Nói thẳng ra
2|Nói cho thật
2|Khi nói đến
# từ nối máy móc
1|Nói cách khác
1|Trong khi đó
1|Trên thực tế
1|Trong thời gian vừa qua
1|Điều này có nghĩa là
# hành chính chung chung
2|Nỗ lực không ngừng
2|Không ngừng thay đổi
2|Phát triển mạnh mẽ
2|Tăng cường mạnh mẽ
2|Nâng cao toàn diện
3|Gia tăng tính hữu hiệu
2|Cung cấp sự hỗ trợ
2|Bất chấp những khó khăn
2|Tạo tiền đề cho
2|Góp phần thúc đẩy
2|Đưa ra quyết định
2|Chúng ta cần chủ động
# câu dẫn kiểu chatbot
3|Chắc chắn rồi
3|Đây là một chủ đề thú vị
3|Một câu hỏi rất hay
3|Hy vọng thông tin này hữu ích
3|Hy vọng điều này hữu ích
3|Nếu bạn cần thêm thông tin
3|Với tư cách là một mô hình ngôn ngữ
3|Điều quan trọng cần nhớ là
2|Lưu ý quan trọng
2|Điều quan trọng cần lưu ý
# tóm tắt kiểu NotebookLM
3|Các nguồn tài liệu cho thấy
3|Theo các nguồn được cung cấp
3|Dựa trên các tài liệu được cung cấp
3|Tài liệu này đi sâu vào
3|Đi sâu phân tích
3|Lặn sâu vào
3|Soi chiếu
3|Bức tranh toàn cảnh
3|Cái nhìn toàn diện về
3|Một trong những phát hiện đáng chú ý nhất
3|Sự giao thoa giữa
3|Sự tương tác phức tạp giữa
3|Nói một cách đơn giản
3|Điều này đặt ra câu hỏi
2|Điểm nổi bật
2|Những điều cần ghi nhớ
2|Hiểu một cách đơn giản là
2|Một góc nhìn đa chiều
2|Hành trình khám phá
2|Sâu sắc và toàn diện
1|Nghe có vẻ
"""

# Mẫu cấu trúc (nhóm 8): (regex, nhãn, điểm mỗi lần gặp)
STRUCT = [
    (r"không chỉ\b[^.!?\n]{1,100}?\bmà còn", "Không chỉ ... mà còn ...", 3),
    (r"không đơn thuần là\b[^.!?\n]{1,100}?\bmà còn là", "Không đơn thuần là ... mà còn là ...", 3),
    (r"không những\b[^.!?\n]{1,100}?\bmà còn", "Không những ... mà còn ...", 3),
    (r"vừa\b[^.!?\n]{1,80}?,\s*vừa\b[^.!?\n]{1,80}?,?\s*đồng thời", "Vừa ... vừa ... đồng thời ...", 3),
    (r"\btừ\s+(?:việc\s+)?[^.!?\n,]{3,40}?\s+đến\s+[^.!?\n,]{3,40}", "Từ ... đến ... (kiểm tra có phải dải thật)", 1),
    (r"một mặt\b[^.!?\n]{1,100}?,\s*mặt khác", "Một mặt ... mặt khác ...", 3),
    (r"sự kết hợp giữa\b[^.!?\n]{1,60}?\bvà\b", "Sự kết hợp giữa ... và ...", 2),
    (r"thông qua việc\b[^.!?\n]{1,100}?,\s*góp phần", "Thông qua việc ... góp phần ...", 3),
    (r"\bviệc\b[^.!?\n]{1,60}?\blà một trong những\b", "Việc ... là một trong những ...", 3),
    (r"không phải là đích đến mà là", "... không phải là đích đến mà là hành trình", 3),
    (r"chính là chìa khóa", "... chính là chìa khóa ...", 3),
    (r"không còn là lựa chọn mà là", "... không còn là lựa chọn mà là yêu cầu tất yếu", 3),
    (r"một\s+[^.!?\n]{2,40}?\s+toàn diện,\s*đồng bộ", "Một ... toàn diện, đồng bộ và bền vững", 3),
    (r"(?m)^\s*[-*•]\s*\*\*[^*\n]+\*\*\s*:", "Gạch đầu dòng [in đậm]: [giải thích]", 3),
    (r"(?:^|(?<=[.!?]\s))việc\b[^.!?\n]{1,60}?\blà (?:rất |vô cùng |hết sức )?(?:cần thiết|quan trọng|thiết yếu)\b", "Việc ... là (rất) cần thiết/quan trọng", 3),
    (r"(?:dù|cho dù|bất kể) (?:bạn|anh|chị|anh chị|quý khách) là [^.!?\n]{1,60}?\bhay\b", "Dù bạn là ... hay ...", 3),
    (r"một trong những [^.;!?\n]{1,60}? nhất\b", "Một trong những ... nhất", 2),
    (r"(?:qua đó|nhằm mục đích)[^\n.]{0,40}(?:khẳng định|nhấn mạnh|đề cao|góp phần)", "Qua đó ... khẳng định/nhấn mạnh/góp phần", 3),
    (r"(?:dù|mặc dù) (?:đối mặt|gặp) (?:một số |nhiều )?thách thức[^.!?]{0,100}?(?:vẫn|tiếp tục)", "Dù đối mặt thách thức ... vẫn ...", 3),
    (r"\bcủa [^\W\d_]+(?: [^\W\d_]+)? của\b", "chuỗi 'của ... của' (lặp sở hữu)", 1),
    (r"không phải (?:là )?[^.!?\n,]{1,50}?,? mà (?:là|chính là)", "Không phải ... mà là ...", 2),
    (r"không có [^.!?\n,]{1,40}, chỉ có", "Không có A, chỉ có B", 3),
    (r"không [^.!?\n,]{1,30}, không [^.!?\n,]{1,30}, chỉ có", "Không ..., không ..., chỉ có ...", 3),
    (r"đừng [^.!?\n,]{1,40}, hãy", "Đừng A, hãy B", 2),
    (r"tưởng chừng[^.!?\n]{1,60}?nhưng thực chất", "Tưởng chừng ... nhưng thực chất ...", 3),
    (r"điều khiến [^.!?\n]{1,30}? nhất là", "Điều khiến ... nhất là ...", 2),
    (r"cuối cùng nhưng không kém phần quan trọng", "Last but not least (dịch sát)", 3),
    (r"vừa mang tính\b[^.!?\n]{1,60}?,?\s*vừa đảm bảo", "Vừa mang tính ... vừa đảm bảo ...", 3),
]

# Nhóm 9: tính từ, trạng từ, danh từ trừu tượng (chỉ báo khi mật độ cao)
ADJ = {
    "cường điệu": ["vô cùng", "hết sức", "cực kỳ", "to lớn", "vượt bậc", "mạnh mẽ", "sâu sắc"],
    "đánh giá chung": ["thiết thực", "đáng kể", "tích cực", "nổi bật", "khả quan", "vượt trội"],
    "bao quát": ["toàn diện", "đồng bộ", "tổng thể", "đa chiều", "xuyên suốt"],
    "chuyên nghiệp": ["bài bản", "chuyên sâu", "chuyên nghiệp", "hệ thống"],
    "đổi mới": ["đột phá", "tiên phong", "sáng tạo", "linh hoạt", "tối ưu", "tối đa hóa", "tối đa hoá"],
    "dài hạn": ["bền vững", "lâu dài", "chiến lược", "vững chắc"],
    "động từ sáo": ["khám phá", "định hình", "thúc đẩy", "tối ưu hóa", "nâng tầm", "khai phóng", "kiến tạo", "điều hướng"],
    "sắc thái trang trọng": ["then chốt", "cốt lõi", "tinh tế"],
    "danh từ trừu tượng": ["đòn bẩy", "hành trình", "sứ mệnh", "khát vọng", "giá trị", "hệ sinh thái", "dấu ấn", "động lực"],
}

POINTS = {4: 10, 3: 7, 2: 4, 1: 1}
LEVEL_NAME = {0: "tín hiệu người (trừ điểm)", 4: "mức 4 (ưu tiên loại bỏ)", 3: "mức 3 (ưu tiên viết lại)",
              2: "mức 2 (kiểm tra ngữ cảnh)", 1: "mức 1 (kiểm tra tần suất)"}


import json, os

LEARNED_PATH = os.environ.get(
    "HUMANIZE_VIET_LEARNED", os.path.join(os.path.dirname(os.path.abspath(__file__)), "learned.json"))
LEARN_CAT = "học tự động"
GOI_Y[LEARN_CAT] = "Cụm do công cụ học từ văn bản AI. Xem lại: nếu là thuật ngữ đúng thì dùng --forget để loại."


def load_learned():
    try:
        with open(LEARNED_PATH, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    d.setdefault("phrases", {})
    d.setdefault("ignore", [])
    return d


def save_learned(d):
    with open(LEARNED_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1, sort_keys=True)


def learned_level(docs):
    """Số văn bản AI chứa cụm -> mức: >=2 mức 1, >=5 mức 2, >=10 mức 3."""
    return 3 if docs >= 10 else 2 if docs >= 5 else 1 if docs >= 2 else 0


def entries():
    """Trả về danh sách dict: cat, level, phrase, delete (gồm cả cụm đã học)."""
    out = _static_entries()
    d = load_learned()
    have = {e["phrase"].lower() for e in out}
    for ph, info in d["phrases"].items():
        lv = learned_level(info.get("docs", 0))
        if lv and ph.lower() not in have and ph not in d["ignore"]:
            out.append({"cat": LEARN_CAT, "level": lv, "phrase": ph, "delete": False, "hint": ""})
    return out


def _parse(text, cat0=""):
    """Đọc dòng 'mức|cụm|cờ|gợi ý'. '@nhóm|gợi ý' đặt gợi ý cho nhóm, '~|từ' là từ theo dõi tần suất."""
    out, freq, cat = [], [], cat0
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("# Sinh bởi"):
            continue
        if line.startswith("#"):
            cat = line[1:].strip()
            continue
        parts = line.split("|")
        if line.startswith("@"):
            GOI_Y[line[1:].split("|")[0]] = parts[1] if len(parts) > 1 else ""
            continue
        if parts[0] == "~":
            freq.append(parts[1].strip())
            continue
        out.append({"cat": cat, "level": int(parts[0]), "phrase": parts[1].strip(),
                    "delete": len(parts) > 2 and parts[2].strip() == "d",
                    "hint": parts[3].strip() if len(parts) > 3 else ""})
    return out, freq


EXT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lexicon_ext.txt")


def _ext():
    try:
        with open(EXT_PATH, encoding="utf-8") as f:
            return _parse(f.read())
    except OSError:
        return [], []


REPO_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lexicon_repo.txt")


def _repo():
    try:
        with open(REPO_PATH, encoding="utf-8") as f:
            return _parse(f.read())[0]
    except OSError:
        return []


OVERRIDE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lexicon_override.txt")


def load_overrides():
    """Điều chỉnh mức sau hiệu chỉnh (tools/calibrate.py): dòng 'mức|cụm|lý do', mức 0 = tắt cụm."""
    out = {}
    try:
        for line in open(OVERRIDE_PATH, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                parts = line.split("|")
                out[parts[1].strip().lower()] = int(parts[0])
    except OSError:
        pass
    return out


def _static_entries():
    base, _ = _parse(TEXT)
    ext, _ = _ext()
    ov = load_overrides()
    out = []
    for e in base + ext + _repo():
        lv = ov.get(e["phrase"].lower())
        if lv is not None:
            if lv == 0:
                continue
            e = dict(e, level=lv)
        out.append(e)
    return out


_EXT_FREQ = _ext()[1]
if _EXT_FREQ:
    ADJ["từ đơn theo dõi tần suất"] = _EXT_FREQ


def lookup(q):
    """Tìm cụm trong từ điển (không phân biệt hoa thường, khớp một phần)."""
    q = " ".join(q.lower().split())
    return [e for e in entries() if q in e["phrase"].lower() or e["phrase"].lower() in q]


def export_md(path, min_level=1):
    from collections import OrderedDict
    cats = OrderedDict()
    for e in entries():
        if e["level"] < min_level:
            continue
        cats.setdefault(e["cat"], {}).setdefault(e["level"], []).append(
            e["phrase"] + (" [tự xoá đầu câu]" if e["delete"] else ""))
    out = ["Từ khoá và cụm AI (sinh từ humanize_viet/lexicon.py và learned.json, đừng sửa tay file này)", "",
           "Trọng số: mức 4 = ưu tiên loại bỏ (10 điểm). Mức 3 = ưu tiên viết lại (7). Mức 2 = kiểm tra ngữ cảnh (4). "
           "Mức 1 = kiểm tra tần suất (chỉ tính khi lặp từ 2 lần).",
           (f"Chỉ liệt kê cụm từ mức {min_level} trở lên. Cụm mức thấp hơn: tra bằng `--lookup`. " if min_level > 1 else "") +
           "Không đưa cả danh sách vào nhóm cấm: cụm mức 1 và 2 có thể đúng trong văn bản chuyên môn. "
           "Bảo vệ thuật ngữ chuyên ngành, trích dẫn, tên văn bản pháp luật, nguyên văn.", ""]
    for c, lv in cats.items():
        out.append(f"== {c} ==\nGợi ý: {GOI_Y.get(c, '')}")
        for k in (4, 3, 2, 1):
            if k in lv:
                out.append(f"  Mức {k}: " + "; ".join(lv[k]))
        out.append("")
    out.append("== mẫu cấu trúc câu (nhận bằng regex) ==")
    out += ["  " + l for _, l, _ in STRUCT]
    out += ["", "== tính từ, danh từ trừu tượng (chỉ báo khi mật độ >3 từ trên 100 từ) =="]
    out += [f"  {g}: " + ", ".join(ws) for g, ws in ADJ.items()]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
