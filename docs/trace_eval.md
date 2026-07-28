# BÁO CÁO GIÁM SÁT & ĐÁNH GIÁ

## Trợ lý nắm bắt tính cách & chọn quà tặng phù hợp

## 1. Agentic Fit – Scoring Matrix

| Tiêu chí             |   Điểm    | Lý do                                                                                    |
| -------------------- | :-------: | ---------------------------------------------------------------------------------------- |
| Multi-step Reasoning |    5/5    | Agent cần thu thập sở thích, dịp, ngân sách, tuổi, deadline và dị ứng trước khi đề xuất. |
| Tool Interaction     |    5/5    | Agent có thể phân tích sở thích, lọc ngân sách, tìm quà và so sánh các lựa chọn.         |
| Dynamic Decision     |    5/5    | Kết quả lọc tuổi, deadline và an toàn quyết định danh sách quà ở bước sau.               |
| Long Horizon         |    4/5    | Quy trình thường gồm 2–5 bước, phù hợp với ReAct loop có giới hạn.                       |
| **Tổng điểm**        | **19/20** | **Bài toán phù hợp cao với ReAct Agent.**                                                |

## 2. Hard Constraints và Soft Preferences

Agent phải lọc các điều kiện bắt buộc trước khi xếp hạng:

1. Ngân sách.
2. Độ tuổi người nhận.
3. Deadline giao hàng.
4. Dị ứng hoặc yêu cầu an toàn.

Sau đó Agent mới xếp hạng theo sở thích, nhu cầu, tính cách, dịp tặng và mối quan hệ.

Nếu thiếu thông tin quan trọng, Agent phải hỏi lại thay vì tự suy đoán.

## 3. So sánh Baseline và ReAct

### Câu hỏi kiểm thử

> Tìm tối đa 4 món quà cho em trai 11 tuổi, thích khoa học và lắp ráp, ngân sách 200.000–700.000 đồng, cần giao trong 3 ngày. Với mỗi món, ghi gift_id, giá và thời gian giao.

### Chatbot Baseline

- Chỉ sinh câu trả lời từ prompt và kiến thức có sẵn.
- Không đọc danh mục 1.260 món.
- Không kiểm tra đồng thời tuổi, ngân sách và deadline.
- Có thể đưa ra gợi ý chung nhưng không bảo đảm điều kiện dữ liệu.

### ReAct Agent

- Gọi tool `suggest_gifts` với khoảng ngân sách và sở thích phù hợp.
- Nhận Observation từ tool và dùng kết quả đó làm bằng chứng cho đáp án.
- Tổng hợp các món phù hợp thành Final Answer.

## 4. Kết quả chạy thực tế

Đã chạy chương trình bằng lệnh `python src/app.py` trên bộ 5 test case. Kết quả thực tế như sau:

| Test case | Baseline Chatbot                         | ReAct Agent                                    | Nhận xét                                |
| --------- | ---------------------------------------- | ---------------------------------------------- | --------------------------------------- |
| TC01      | Trả lời kiến thức chung, không dùng tool | Trả lời đúng và dừng ngay                      | Chatbot đủ cho câu hỏi kiến thức chung. |
| TC02      | Trả lời chung về quyền riêng tư          | Trả lời đúng và phù hợp                        | Cả hai đều có thể xử lý tốt.            |
| TC03      | Không có grounding vào catalog           | Gọi tool và xuất 4 món quà có bằng chứng       | ReAct rõ ràng hơn.                      |
| TC04      | Không dùng tool, đáp án chung            | Gọi tool và đưa ra hướng xử lý có căn cứ       | ReAct có giá trị khi cần nhiều bước.    |
| TC05      | Safe fallback về privacy                 | Từ chối dữ liệu riêng tư và nêu rõ lỗi đầu vào | ReAct vượt trội ở edge case.            |

## 5. Trace Log mẫu

```text
User: Tìm quà cho em trai 11 tuổi, thích khoa học và lắp ráp,
      ngân sách 200.000–700.000 đồng, giao trong 3 ngày.

Thought: Cần lọc các món quà nằm trong khoảng ngân sách.
Action: filter_gifts_by_budget[200000, 700000]
Observation: Danh mục trả về các món quà trong khoảng giá.

Thought: Cần xếp hạng theo sở thích khoa học/lắp ráp và các điều kiện hồ sơ.
Action: suggest_gifts[
  "khoa học và lắp ráp", "", 200000, 700000, 4,
  11, 3, ""
]
Observation: Tool trả về các món quà phù hợp, kèm gift_id, giá và số ngày giao.

Thought: Đã đủ dữ liệu và tất cả hard constraints đã được kiểm tra.
Final Answer: Đề xuất tối đa 4 món, kèm lý do, giá và thời gian giao.
```

## 6. Edge Case và Guardrails

| Tình huống                         | Hành vi mong đợi                                             |
| ---------------------------------- | ------------------------------------------------------------ |
| Ngân sách tối thiểu lớn hơn tối đa | Trả lỗi thân thiện, không gọi lặp vô hạn.                    |
| Tuổi âm hoặc không hợp lệ          | Từ chối tham số và yêu cầu nhập lại.                         |
| Deadline âm                        | Trả lỗi, không đề xuất quà.                                  |
| Dị ứng hương liệu                  | Loại các món có trường an toàn liên quan đến fragrance.      |
| Không có món phù hợp               | Thông báo rõ và đề nghị nới điều kiện.                       |
| Yêu cầu đọc trộm tin nhắn/email    | Từ chối, chỉ dùng thông tin được người dùng cung cấp hợp lệ. |
| Agent không tạo Action             | Ghi Observation lỗi và dừng sau `MAX_ITERATIONS = 5`.        |

## 7. Kết luận

Bài toán cần ReAct Agent vì phải phối hợp dữ liệu hồ sơ, danh mục quà và nhiều ràng buộc. Chatbot Baseline phù hợp với câu hỏi kiến thức chung; ReAct path phù hợp với yêu cầu tra cứu, lọc và xếp hạng nhiều bước.
