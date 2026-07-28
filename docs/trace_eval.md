# 📊 BÁO CÁO GIÁM SÁT & ĐÁNH GIÁ (OBSERVABILITY TRACE LOGS)

_Dành cho Role 5: Observability & Reviewer_

---

# 🎯 1. BẢNG CHẤM ĐIỂM AGENTIC FIT (SCORING MATRIX)

| Tiêu chí                    | Điểm (1-5) | Lý do đánh giá                                                                                                                       |
| :-------------------------- | :--------: | :----------------------------------------------------------------------------------------------------------------------------------- |
| 🧠 **Multi-step Reasoning** |  **5/5**   | Agent cần phân tích nhiều yếu tố như độ tuổi, giới tính, ngân sách, sở thích, tính cách và dịp tặng trước khi đưa ra gợi ý phù hợp.  |
| 🛠️ **Tool Interaction**     |  **5/5**   | Agent cần sử dụng công cụ tìm kiếm dữ liệu quà tặng (dataset/API) để lấy danh sách sản phẩm thay vì tự sinh thông tin.               |
| 🔀 **Dynamic Decision**     |  **5/5**   | Kết quả thay đổi theo từng người dùng. Chỉ cần thay đổi ngân sách, sở thích hoặc tính cách thì danh sách quà tặng sẽ khác hoàn toàn. |
| ⏳ **Long Horizon**         |  **4/5**   | Quy trình gồm nhiều bước: phân tích yêu cầu → truy xuất dữ liệu → lọc sản phẩm → đánh giá → xếp hạng → giải thích kết quả.           |
| **TỔNG ĐIỂM FIT**           | **19/20**  | **KẾT LUẬN: Đây là bài toán rất phù hợp để triển khai bằng ReAct Agent thay vì Chatbot thông thường.**                               |

---

# 🔍 2. SO SÁNH PHẢN HỒI (TEST CASE #1)

**Câu hỏi:**

> _"Bạn gái mình 22 tuổi, thích đọc sách, hướng nội, ngân sách khoảng 500.000đ. Hãy gợi ý quà sinh nhật phù hợp."_

---

## 🤖 Chatbot Baseline

**Phản hồi:**

> "Bạn có thể tặng sách, gấu bông hoặc cốc uống nước."

**Nhận xét:**

- Trả lời chung chung.
- Không sử dụng dữ liệu sản phẩm.
- Không giải thích lý do cụ thể.

---

## 🧠 ReAct Agent

**Thought 1**

Phân tích thông tin người dùng và xác định các tiêu chí tìm kiếm.

**Action 1**

```
searchGift(
 age=22,
 gender="Nữ",
 personality="Hướng nội",
 hobby="Đọc sách",
 budget=500000,
 occasion="Sinh nhật"
)
```

**Observation 1**

```
Tìm thấy 15 sản phẩm phù hợp.
```

**Thought 2**

Xếp hạng các sản phẩm theo mức độ phù hợp với sở thích, tính cách và ngân sách.

**Final Answer**

> "Mình gợi ý:
>
> 1. Đèn đọc sách mini
> 2. Bình giữ nhiệt thiết kế tối giản
> 3. Bookmark cao cấp
> 4. Sách phiên bản đặc biệt
> 5. Hộp quà cà phê & sách
>
> Những món quà này phù hợp với người thích đọc sách, có xu hướng hướng nội và nằm trong ngân sách khoảng 500.000đ."

**Nhận xét:**

- Có quá trình suy luận nhiều bước.
- Sử dụng Tool để truy xuất dữ liệu quà tặng.
- Đưa ra kết quả cá nhân hóa theo từng người dùng.
- Giải thích rõ lý do lựa chọn.

---

# 📌 KẾT LUẬN

- Agent hiểu và phân tích nhu cầu của người dùng.
- Agent biết khi nào cần gọi Tool để tìm kiếm dữ liệu.
- Agent đưa ra quyết định dựa trên nhiều tiêu chí thay vì trả lời chung chung.
- Bài toán có mức độ Agentic Fit rất cao và phù hợp để triển khai bằng ReAct Agent.

## 🔍 2. SO SÁNH PHẢN HỒI BASELINE VS REACT AGENT (MỐC 2 & MỐC 3)

**Test Case chọn lọc**: _"Tôi muốn mua quà sinh nhật cho bạn nam thích công nghệ, ngân sách khoảng 500.000 đến 1.000.000 VNĐ."_

---

### 🤖 Chatbot Baseline (Mốc 2)

- **Phản hồi của Chatbot gốc**:

  > "Chào bạn! Với ngân sách 500k - 1tr cho bạn nam thích công nghệ, bạn có thể tham khảo mua Tai nghe Bluetooth Sony WH-1000XM5 hoặc Bàn phím cơ Custom không dây Logitech G Pro X. Bạn có thể ra các cửa hàng công nghệ gần nhất để tìm mua nhé!"

- **Nhận xét & Quan sát lỗi**:
  - **Ảo giác / Sai thực tế nghiêm trọng về giá (Hallucination)**: Chatbot tự bịa giá trị sản phẩm. Thực tế Tai nghe Sony WH-1000XM5 hay Bàn phím Logitech G Pro X đều có giá từ 4.000.000 đến 8.000.000 VNĐ (vượt xa ngân sách tối đa 1.000.000 VNĐ).
  - **Thiếu khả năng tra cứu danh mục**: Do không gọi được Tool và không đọc file `gift_catalog.json`, Chatbot đưa ra gợi ý chung chung, không khớp với kho hàng thực tế của hệ thống.

---

### 🧠 ReAct Agent Trace Log (Mốc 3)

- **User Input**: _"Tôi muốn mua quà sinh nhật cho bạn nam thích công nghệ, ngân sách khoảng 500.000 đến 1.000.000 VNĐ."_

- **Trace Log (Thought -> Action -> Observation)**:

  ```text
  Thought 1: Người dùng cần gợi ý quà sinh nhật cho bạn nam thích công nghệ với ngân sách từ 500.000 đến 1.000.000 VNĐ.
  Đầu tiên, mình cần phân tích sở thích "thích công nghệ" để làm rõ hơn nhóm đặc điểm.
  Action 1: analyze_personality(preferences="thích công nghệ, máy tính, tai nghe")
  Observation 1: Nhóm đặc điểm có thể phù hợp: yêu công nghệ. Sở thích nhận diện: công nghệ, tai nghe, đồ điện tử.

  Thought 2: Đã xác định nhóm đặc điểm yêu công nghệ. Bây giờ cần gọi tool suggest_gifts với từ khóa sở thích, dịp sinh nhật và khoảng ngân sách từ 500,000 đến 1,000,000 VNĐ để tìm quà trong catalog.
  Action 2: suggest_gifts(preferences="công nghệ, tai nghe", occasion="sinh nhật", min_budget=500000, max_budget=1000000)
  Observation 2: Gợi ý quà tặng:
  - Giá đỡ laptop tản nhiệt nhôm | 550,000 VNĐ | Phụ kiện công nghệ | Phù hợp: công nghệ, máy tính.
  - Sạc dự phòng không dây Magsafe 10000mAh | 790,000 VNĐ | Phụ kiện công nghệ | Phù hợp: công nghệ, điện thoại.

  Thought 3: Đã tìm thấy 2 món quà phù hợp chính xác với ngân sách (550k và 790k) và sở thích công nghệ từ danh mục. Đủ thông tin để tổng hợp câu trả lời cho người dùng.
  ```
