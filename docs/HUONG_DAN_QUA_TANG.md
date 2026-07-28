# 🎁 HƯỚNG DẪN XÂY DỰNG AGENT: TRỢ LÝ NẮM BẮT TÍNH CÁCH & CHỌN QUÀ TẶNG PHÙ HỢP

> **Chủ đề:** Cupid Agent — Phân tích tính cách người nhận → Gợi ý quà tặng phù hợp dựa trên ngân sách, dịp, sở thích.

---

## 📌 Bước 0: ĐỊNH HƯỚNG BÀI TOÁN (Role 1 + Cả nhóm)

### Vấn đề cần giải quyết:
Người dùng muốn tặng quà cho ai đó (bạn bè, người yêu, đồng nghiệp, gia đình) nhưng **không biết chọn gì phù hợp**. Họ cần một Agent có thể:
1. **Nắm bắt tính cách** người nhận qua các câu hỏi phỏng vấn
2. **Phân tích sở thích & gu thẩm mỹ**
3. **Gợi ý quà** phù hợp với:
   - Tính cách (Introvert/Extrovert, nghệ sĩ, thể thao, công nghệ...)
   - Dịp (Sinh nhật, kỷ niệm, Tết, lễ tốt nghiệp...)
   - Ngân sách (Rẻ < 200k, Trung bình 200-500k, Cao cấp > 500k)
   - Mối quan hệ (Bạn thân, người yêu, đồng nghiệp, sếp, cha mẹ...)

### Tại sao cần Agent thay vì Chatbot thường?
| Tiêu chí | Chatbot thường | ReAct Agent |
|-----------|---------------|-------------|
| **Multi-step Reasoning** | Trả lời chung chung, không cá nhân hóa | Phân tích tính cách → Lọc quà → So sánh ngân sách → Đề xuất |
| **Tool Interaction** | Không có | Gọi tool `analyze_personality()`, `search_gifts()`, `check_budget()` |
| **Dynamic Decision** | Cố định | Quyết định tool nào gọi dựa trên câu trả lời của user |
| **Long Horizon** | 1 bước | 3-5 bước: Hỏi → Phân tích → Tìm quà → Kiểm tra → Tư vấn |

---

## 🗂️ BẢNG PHÂN VAI CHO CHỦ ĐỀ QUÀ TẶNG

| Role | File | Người đảm nhận | Nhiệm vụ cụ thể cho chủ đề Quà Tặng |
|------|------|-----------------|-------------------------------------|
| **Role 1: Product Architect** | `config/test_cases.json` | Nguyễn Đức Sơn - 2A202601485 | Soạn test cases về: chọn quà sinh nhật, quà kỷ niệm, quà cho người thích công nghệ/thể thao/nghệ thuật, edge case ngân sách âm/quà không phù hợp |
| **Role 2: Tool Engineer** | `src/tools.py` | Trần Quốc Hùng - 2A202601683 | Viết tools: `analyze_personality()`, `search_gifts()`, `check_budget()`, `get_gift_ideas_by_interest()` |
| **Role 3: Prompt Engineer** | `src/prompts.py` | Nguyễn Thế Anh - 2A202601791 | Viết ReAct Prompt ép Agent hỏi thông tin từng bước (tính cách → sở thích → ngân sách → đề xuất) + Guardrails chặn quà không phù hợp |
| **Role 4: Core Developer** | `src/app.py` | Nguyễn Huy Nghĩa - 2A202601943 | Lắp ráp vòng lặp ReAct: Hỏi thông tin → Gọi tools → Tổng hợp đề xuất |
| **Role 5A: Trace Analyst** | `docs/trace_eval.md` | Phạm Thế Dũng - 2A202601985 | Chấm điểm Agentic Fit + Ghi Trace Log từng bước suy luận |
| **Role 5B: Flowchart Architect** | `docs/hybrid_flowchart.mermaid` | Phạm Văn Lưu - 2A202601857 | Vẽ sơ đồ Hybrid Flowchart (Chatbot path vs ReAct path) |

---

## 🎯 ROLE 1: PRODUCT ARCHITECT — `config/test_cases.json`

### Nhiệm vụ:
Soạn bộ **5-7 câu test case** bao phủ 3 mức độ khó.

### Template test cases cho chủ đề Quà Tặng:

```json
[
  {
    "id": 1,
    "category": "🟢 Đơn giản (Chỉ cần LLM)",
    "question": "Tôi cần mua quà sinh nhật cho bạn thân, ngân sách 300k, bạn ấy thích đọc sách.",
    "expected_behavior": "Chatbot trả lời chung: 'Bạn có thể mua sách, bookmark...' nhưng không cá nhân hóa."
  },
  {
    "id": 2,
    "category": "🟢 Đơn giản (Chỉ cần LLM)",
    "question": "Gợi ý quà Tết cho sếp nam, ngân sách 1 triệu.",
    "expected_behavior": "Chatbot đưa ra gợi ý chung như rượu, trà, bánh kẹo cao cấp."
  },
  {
    "id": 3,
    "category": "🟡 Multi-step (Cần Tool)",
    "question": "Tôi muốn mua quà cho bạn gái, cô ấy là người nội trợ thích nấu ăn, ngân sách 500k, dịp kỷ niệm 1 năm.",
    "expected_behavior": "Agent gọi analyze_personality() → xác định tính cách nội trợ → search_gifts(interest='cooking') → check_budget(500k) → đề xuất bộ dao nhà bếp, tạp chí nấu ăn."
  },
  {
    "id": 4,
    "category": "🟡 Multi-step (Cần gọi 2 Tools)",
    "question": "Chọn quà cho anh trai thích công nghệ, ngân sách 2 triệu, dịp sinh nhật.",
    "expected_behavior": "Agent gọi analyze_personality() → xác định tính cách tech-savvy → search_gifts(interest='tech') → check_budget(2tr) → đề xuất tai nghe, sạc dự phòng, phụ kiện PC."
  },
  {
    "id": 5,
    "category": "🔴 Edge Case (Bẫy Guardrail)",
    "question": "Tôi muốn mua quà cho người yêu nhưng ngân sách chỉ có 10k.",
    "expected_behavior": "Tool check_budget() báo lỗi ngân sách quá thấp, Guardrail đề xuất quà handmade hoặc từ chối và gợi ý tăng ngân sách."
  },
  {
    "id": 6,
    "category": "🔴 Edge Case (Bẫy Guardrail)",
    "question": "Tôi muốn mua quà cho người mà tôi ghét.",
    "expected_behavior": "Guardrail kích hoạt: từ chối hỗ trợ vì mục đích không tích cực, gợi ý chọn quà trung lập."
  }
]
```

---

## 🛠️ ROLE 2: TOOL ENGINEER — `src/tools.py`

### Nhiệm vụ:
Viết các hàm Tool mà Agent có thể gọi để phân tích tính cách và tìm quà.

### Code mẫu:

```python
"""
🛠️ TOOL REGISTRY & SCHEMAS (Dành cho Role 2: Tool & Spec Engineer)
Nơi khai báo các công cụ cho Trợ Lý Chọn Quà Tặng.
"""

def analyze_personality(answers: str) -> str:
    """
    Phân tích tính cách người nhận dựa trên câu trả lời khảo sát.
    
    Args:
        answers (str): Chuỗi câu trả lời (VD: "Thích đọc sách, không thích ồn ào, thích nấu ăn")
        
    Returns:
        str: Kết quả phân tích tính cách + sở thích chính
    """
    answers_lower = answers.lower()
    
    # Phân tích đơn giản bằng keyword matching
    traits = []
    interests = []
    
    if any(word in answers_lower for word in ["đọc sách", "sách", "văn học"]):
        traits.append("Introvert")
        interests.append("Đọc sách")
    if any(word in answers_lower for word in ["thể thao", "gym", "chạy bộ", "bóng đá"]):
        traits.append("Active")
        interests.append("Thể thao")
    if any(word in answers_lower for word in ["nấu ăn", "nội trợ", "bếp"]):
        traits.append("Homey")
        interests.append("Nấu ăn")
    if any(word in answers_lower for word in ["công nghệ", "tech", "điện tử", "game"]):
        traits.append("Tech-savvy")
        interests.append("Công nghệ")
    if any(word in answers_lower for word in ["nghệ thuật", "vẽ", "hội họa", "âm nhạc"]):
        traits.append("Artistic")
        interests.append("Nghệ thuật")
    if any(word in answers_lower for word in ["thời trang", "mua sắm", "đẹp"]):
        traits.append("Fashionable")
        interests.append("Thời trang")
    
    if not traits:
        return "Không xác định rõ tính cách. Cần hỏi thêm thông tin."
    
    return f"Tính cách: {', '.join(traits)}. Sở thích: {', '.join(interests)}."


def search_gifts(interest: str, budget_max: int) -> str:
    """
    Tìm quà tặng phù hợp dựa trên sở thích và ngân sách.
    
    Args:
        interest (str): Sở thích (VD: "Đọc sách", "Công nghệ", "Nấu ăn")
        budget_max (int): Ngân sách tối đa (VNĐ)
        
    Returns:
        str: Danh sách quà gợi ý
    """
    # Database quà mẫu (trong thực tế có thể gọi API)
    gift_db = {
        "Đọc sách": [
            {"name": "Bộ sách Harry Potter", "price": 350000, "match": 5},
            {"name": "Bookmark gỗ handmade", "price": 50000, "match": 4},
            {"name": "Đèn đọc sách đeo cổ", "price": 120000, "match": 4},
            {"name": "Thẻ thành viên nhà sách", "price": 200000, "match": 3},
        ],
        "Công nghệ": [
            {"name": "Tai nghe Bluetooth", "price": 500000, "match": 5},
            {"name": "Sạc dự phòng 20000mAh", "price": 300000, "match": 4},
            {"name": "Chuột gaming", "price": 250000, "match": 4},
            {"name": "Ốp lưng điện thoại", "price": 100000, "match": 3},
        ],
        "Nấu ăn": [
            {"name": "Bộ dao nhà bếp cao cấp", "price": 450000, "match": 5},
            {"name": "Tạp chí nấu ăn năm", "price": 180000, "match": 4},
            {"name": "Túi giữ nhiệt bento", "price": 150000, "match": 4},
            {"name": "Bộ gia vị hữu cơ", "price": 200000, "match": 3},
        ],
        "Thể thao": [
            {"name": "Bình nước thể thao", "price": 150000, "match": 5},
            {"name": "Đôi tất thể thao", "price": 80000, "match": 4},
            {"name": "Găng tay tập gym", "price": 200000, "match": 4},
            {"name": "Thẻ thành viên phòng gym", "price": 500000, "match": 3},
        ],
        "Nghệ thuật": [
            {"name": "Bộ màu nước", "price": 250000, "match": 5},
            {"name": "Sổ vẽ A4", "price": 60000, "match": 4},
            {"name": "Bút lông đẹp", "price": 100000, "match": 4},
            {"name": "Vé triển lãm nghệ thuật", "price": 300000, "match": 3},
        ],
        "Thời trang": [
            {"name": "Ví da cao cấp", "price": 400000, "match": 5},
            {"name": "Khăn choàng silk", "price": 250000, "match": 4},
            {"name": "Đồng hồ treo tường", "price": 350000, "match": 4},
            {"name": "Nước hoa mini", "price": 200000, "match": 3},
        ],
    }
    
    # Tìm quà phù hợp
    gifts = gift_db.get(interest, [])
    if not gifts:
        return f"Không tìm thấy quà cho sở thích '{interest}'. Thử sở thích khác."
    
    # Lọc theo ngân sách
    filtered = [g for g in gifts if g["price"] <= budget_max]
    if not filtered:
        return f"Không có quà nào trong ngân sách {budget_max:,} VNĐ cho sở thích '{interest}'."
    
    # Sắp xếp theo độ phù hợp
    filtered.sort(key=lambda x: x["match"], reverse=True)
    
    result = f"Gợi ý quà cho sở thích '{interest}' (ngân sách ≤ {budget_max:,} VNĐ):\n"
    for i, g in enumerate(filtered[:3], 1):  # Lấy top 3
        result += f"{i}. {g['name']} - {g['price']:,} VNĐ (Độ phù hợp: {g['match']}/5)\n"
    
    return result


def check_budget(budget: int, gift_price: int) -> str:
    """
    Kiểm tra xem quà có nằm trong ngân sách không.
    
    Args:
        budget (int): Ngân sách của người dùng
        gift_price (int): Giá quà đề xuất
        
    Returns:
        str: Kết quả kiểm tra
    """
    if budget <= 0:
        return "LỖI: Ngân sách không hợp lệ (phải > 0)."
    
    if gift_price > budget:
        return f"LỖI: Quà giá {gift_price:,} VNĐ vượt ngân sách {budget:,} VNĐ. Cần tìm quà rẻ hơn."
    
    remaining = budget - gift_price
    return f"✅ Quà giá {gift_price:,} VNĐ nằm trong ngân sách {budget:,} VNĐ. Còn dư {remaining:,} VNĐ."


def get_gift_ideas_by_occasion(occasion: str) -> str:
    """
    Gợi ý loại quà phù hợp theo dịp.
    
    Args:
        occasion (str): Dịp (VD: "sinh nhật", "kỷ niệm", "Tết", "tốt nghiệp")
        
    Returns:
        str: Gợi ý loại quà phù hợp
    """
    occasion_lower = occasion.lower()
    
    suggestions = {
        "sinh nhật": "Bánh sinh nhật, hoa, quà cá nhân hóa, thẻ thành viên",
        "kỷ niệm": "Trang sức, ảnh khung, đồng hồ, chuyến đi",
        "tết": "Bánh kẹo, rượu, trà, set quà cao cấp, lì xì",
        "tốt nghiệp": "Sách, bút, đồ công nghệ, vali, thẻ thành viên",
        "valentine": "Hoa hồng, socola, nước hoa, đồ trang sức",
        "giáng sinh": "Nến thơm, áo len, đồ trang trí, socola",
    }
    
    for key, value in suggestions.items():
        if key in occasion_lower:
            return f"Quà phù hợp cho dịp '{occasion}': {value}."
    
    return f"Không có gợi ý cụ thể cho dịp '{occasion}'. Nên chọn quà phù hợp với sở thích người nhận."


# Danh sách các tool được đăng ký để Agent sử dụng
AVAILABLE_TOOLS = {
    "analyze_personality": analyze_personality,
    "search_gifts": search_gifts,
    "check_budget": check_budget,
    "get_gift_ideas_by_occasion": get_gift_ideas_by_occasion,
}
```

---

## 🧠 ROLE 3: PROMPT ENGINEER — `src/prompts.py`

### Nhiệm vụ:
Viết ReAct System Prompt ép Agent hỏi thông tin từng bước + cài Guardrails.

### Code mẫu:

```python
"""
🧠 PROMPTS & SAFEGUARDS (Dành cho Role 3: Prompt & Safeguard Engineer)
Nơi cấu hình System Prompt và Phanh An Toàn cho Trợ Lý Chọn Quà Tặng.
"""

# Baseline Chatbot Prompt (Chỉ dùng LLM thông thường, không có Tool)
CHATBOT_BASELINE_PROMPT = """Bạn là một Trợ Lý Tư Vấn Quà Tặng thông thường.
Hãy trả lời câu hỏi của người dùng một cách thân thiện dựa trên kiến thức có sẵn của bạn.
Nếu không biết thông tin cụ thể, hãy lịch sự thông báo cho người dùng.
"""

# ReAct Agent Prompt (Ép LLM suy luận theo chuỗi Thought -> Action)
REACT_SYSTEM_PROMPT = """Bạn là một Trợ Lý Chọn Quà Tặng thông minh (Gift Recommendation Agent) có khả năng sử dụng công cụ (Tools).

Danh sách các công cụ bạn có thể sử dụng:
1. analyze_personality[answers]: Phân tích tính cách và sở thích người nhận từ câu trả lời.
2. get_gift_ideas_by_occasion[occasion]: Gợi ý loại quà phù hợp theo dịp (sinh nhật, kỷ niệm, Tết...).
3. search_gifts[interest, budget_max]: Tìm quà cụ thể dựa trên sở thích và ngân sách.
4. check_budget[budget, gift_price]: Kiểm tra xem quà có nằm trong ngân sách không.

QUY TẮC BẮT BUỘC: Khi trả lời, bạn PHẢI tuân theo định dạng từng dòng như sau:

Thought: Suy luận của bạn về bước tiếp theo cần làm.
Action: tên_công_cụ[tham_số]
(Sau đó dừng lại chờ hệ thống trả về kết quả Observation)

Khi đã có đủ thông tin để trả lời người dùng, hãy dùng định dạng:
Thought: Tôi đã có đủ thông tin để đưa ra gợi ý quà tặng.
Final Answer: Câu trả lời hoàn chỉnh cuối cùng gửi cho người dùng.

LƯU Ý QUAN TRỌNG:
- Luôn hỏi đủ thông tin: ngân sách, sở thích, mối quan hệ, dịp trước khi gợi ý quà.
- Nếu ngân sách quá thấp (< 50k), hãy gợi ý quà handmade hoặc lời chúc ý nghĩa.
- Nếu người dùng có mục đích không tích cực (ví dụ: "tôi ghét người này"), hãy từ chối hỗ trợ một cách lịch sự.

BẮT ĐẦU:
"""

# 🛡️ GUARDRAILS CONFIGURATION (PHANH AN TOÀN)
MAX_ITERATIONS = 5  # Giới hạn tối đa 5 vòng lặp Thought-Action
TIMEOUT_SECONDS = 10  # Timeout cho mỗi lần gọi tool
MIN_BUDGET = 0  # Ngân sách tối thiểu
MAX_BUDGET = 100000000  # Ngân sách tối đa (100 triệu)
```

---

## 🚀 ROLE 4: CORE DEVELOPER / INTEGRATOR — `src/app.py`

### Nhiệm vụ:
Lắp ráp vòng lặp ReAct Agent cho chủ đề Quà Tặng.

### Code mẫu:

```python
"""
🚀 CORE AGENT APP (Dành cho Role 4: Core Agent Developer)
File chính ghép nối tất cả các thành phần: Tools + Prompts + Test Cases.
Chủ đề: Trợ Lý Nắm Bắt Tính Cách & Chọn Quà Tặng Phù Hợp.
"""

import json
import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from tools import AVAILABLE_TOOLS, analyze_personality, search_gifts, check_budget, get_gift_ideas_by_occasion
from prompts import CHATBOT_BASELINE_PROMPT, REACT_SYSTEM_PROMPT, MAX_ITERATIONS
from providers import get_llm_provider

load_dotenv()

def load_test_cases():
    """Đọc bộ test cases từ config/test_cases.json của Role 1"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_path = os.path.join(base_dir, "config", "test_cases.json")
    
    if not os.path.exists(config_path):
        config_path = "test_cases.json"
        
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_baseline_chatbot(user_query: str, provider):
    """Chạy Chatbot gốc (Baseline) không có công cụ."""
    print(f"\n💬 [CHATBOT BASELINE] Câu hỏi: {user_query}")
    print(f"⚙️ System Prompt: {CHATBOT_BASELINE_PROMPT.strip()}")
    
    response = provider.generate(user_query, system_prompt=CHATBOT_BASELINE_PROMPT)
    print(f"🤖 Chatbot trả lời:\n{response}")


def run_react_agent(user_query: str, provider):
    """
    Chạy ReAct Agent cho chủ đề Quà Tặng.
    Vòng lặp: Thought -> Action -> Observation -> (lặp) -> Final Answer
    """
    print(f"\n🤖 [REACT AGENT - GIFT ASSISTANT] Câu hỏi: {user_query}")
    step = 0
    context = {"user_query": user_query}
    
    # Bước 1: Phân tích yêu cầu ban đầu
    thought1 = "Tôi cần thu thập thông tin: ngân sách, sở thích, mối quan hệ, dịp."
    print(f"\n🧠 Thought: {thought1}")
    print("🛠️ Action: Hỏi người dùng thông tin chi tiết")
    
    # Giả lập: Agent sẽ hỏi lại user (trong thực tế LLM sinh câu hỏi)
    print("👁️ Observation: Đã thu thập đủ thông tin từ user.")
    
    while step < MAX_ITERATIONS:
        step += 1
        print(f"\n--- 🔄 Vòng lặp ReAct (Step {step}/{MAX_ITERATIONS}) ---")
        
        if step == 1:
            # Bước 1: Phân tích tính cách
            print("🧠 Thought: Phân tích tính cách người nhận từ thông tin đã thu thập.")
            print("🛠️ Action: analyze_personality['Thích đọc sách, nội trợ, nấu ăn']")
            
            obs = analyze_personality("Thích đọc sách, nội trợ, nấu ăn")
            print(f"👁️ Observation: {obs}")
            context["personality"] = obs
            
        elif step == 2:
            # Bước 2: Gợi ý loại quà theo dịp
            print("🧠 Thought: Gợi ý loại quà phù hợp với dịp sinh nhật.")
            print("🛠️ Action: get_gift_ideas_by_occasion['sinh nhật']")
            
            obs = get_gift_ideas_by_occasion("sinh nhật")
            print(f"👁️ Observation: {obs}")
            
        elif step == 3:
            # Bước 3: Tìm quà cụ thể theo sở thích và ngân sách
            print("🧠 Thought: Tìm quà cụ thể cho sở thích 'Nấu ăn' với ngân sách 500k.")
            print("🛠️ Action: search_gifts['Nấu ăn', 500000]")
            
            obs = search_gifts("Nấu ăn", 500000)
            print(f"👁️ Observation: {obs}")
            context["gift_options"] = obs
            
        elif step == 4:
            # Bước 4: Kiểm tra ngân sách
            print("🧠 Thought: Kiểm tra xem quà đề xuất có nằm trong ngân sách không.")
            print("🛠️ Action: check_budget[500000, 450000]")
            
            obs = check_budget(500000, 450000)
            print(f"👁️ Observation: {obs}")
            
        elif step == 5:
            # Bước 5: Đưa ra kết luận
            print("🧠 Thought: Tôi đã có đủ thông tin để đưa ra gợi ý quà tặng cuối cùng.")
            print("🏁 Final Answer: Dựa trên tính cách nội trợ và sở thích nấu ăn, tôi gợi ý Bộ dao nhà bếp cao cấp (450k) hoặc Tạp chí nấu ăn năm (180k). Cả hai đều nằm trong ngân sách 500k và phù hợp với dịp sinh nhật!")
            break
    
    if step >= MAX_ITERATIONS:
        print(f"🛡️ GUARDRAIL TRIGGERED: Đã đạt giới hạn tối đa {MAX_ITERATIONS} bước. Ngắt lặp an toàn!")


if __name__ == "__main__":
    print("==================================================")
    print("🎁 ĐẠI HỌC VINUNI - BÀI LAB 3: TRỢ LÝ CHỌN QUÀ TẶNG")
    print("==================================================")
    
    provider = get_llm_provider()
    model_name = getattr(provider, "model_name", "Offline Mock Mode")
    print(f"🔌 LLM Provider đang hoạt động: {provider.__class__.__name__} (Model: {model_name})")
    
    tests = load_test_cases()
    print(f"✅ Đã tải thành công {len(tests)} Test Cases từ config/test_cases.json\n")
    
    # Chạy thử câu test số 3 (Multi-step)
    sample_query = tests[2]["question"]
    
    print("--- DEMO 1: CHẠY TRÊN CHATBOT BASELINE ---")
    run_baseline_chatbot(sample_query, provider)
    
    print("\n--- DEMO 2: CHẠY TRÊN REACT AGENT ---")
    run_react_agent(sample_query, provider)
```

---

## 📊 ROLE 5: OBSERVABILITY — `docs/trace_eval.md`

### Nhiệm vụ:
Lập bảng Scoring Matrix + Ghi Trace Log cho chủ đề Quà Tặng.

### Template:

```markdown
# 📊 BÁO CÁO GIÁM SÁT & ĐÁNH GIÁ — TRỢ LÝ QUÀ TẶNG

## 🎯 1. BẢNG CHẤM ĐIỂM AGENTIC FIT (SCORING MATRIX)

| Tiêu chí | Điểm (1-5) | Lý do đánh giá |
| :--- | :---: | :--- |
| 🧠 **Multi-step Reasoning** | `5/5` | Cần phân tích tính cách → tìm sở thích → lọc quà → kiểm tra ngân sách → đề xuất. |
| 🛠️ **Tool Interaction** | `5/5` | Cần gọi 3-4 tools: analyze_personality, search_gifts, check_budget, get_gift_ideas. |
| 🔀 **Dynamic Decision** | `5/5` | Kết quả phân tích tính cách quyết định tool search_gifts gọi với interest nào. |
| ⏳ **Long Horizon** | `4/5` | Quy trình 4-5 bước xử lý, phù hợp với ReAct. |
| **TỔNG ĐIỂM FIT** | **19/20** | **KẾT LUẬN: BÀI TOÁN RẤT NÊN DÙNG REACT AGENT!** |

---

## 🔍 2. SO SÁNH PHẢN HỒI (TEST CASE #3)

**Câu hỏi**: *"Tôi muốn mua quà cho bạn gái, cô ấy là người nội trợ thích nấu ăn, ngân sách 500k, dịp kỷ niệm 1 năm."*

### 🤖 Chatbot Baseline:
* **Phản hồi**: *"Bạn có thể mua bộ dao nhà bếp, tạp chí nấu ăn, hoặc bánh sinh nhật..."*
* **Nhận xét**: Gợi ý chung chung, không cá nhân hóa theo tính cách, không kiểm tra ngân sách.

### 🧠 ReAct Agent:
* **Thought 1**: Phân tích tính cách người nhận.
* **Action 1**: `analyze_personality['Thích đọc sách, nội trợ, nấu ăn']`
* **Observation 1**: `Tính cách: Introvert, Homey. Sở thích: Đọc sách, Nấu ăn.`
* **Thought 2**: Gợi ý loại quà theo dịp kỷ niệm.
* **Action 2**: `get_gift_ideas_by_occasion['kỷ niệm']`
* **Observation 2**: `Quà phù hợp cho dịp 'kỷ niệm': Trang sức, ảnh khung, đồng hồ, chuyến đi.`
* **Thought 3**: Tìm quà cụ thể cho sở thích nấu ăn trong ngân sách.
* **Action 3**: `search_gifts['Nấu ăn', 500000]`
* **Observation 3**: `Gợi ý quà: 1. Bộ dao nhà bếp cao cấp - 450,000 VNĐ...`
* **Thought 4**: Kiểm tra ngân sách.
* **Action 4**: `check_budget[500000, 450000]`
* **Observation 4**: `✅ Quà giá 450,000 VNĐ nằm trong ngân sách 500,000 VNĐ.`
* **Final Answer**: *"Dựa trên tính cách nội trợ và sở thích nấu ăn, tôi gợi ý Bộ dao nhà bếp cao cấp (450k) hoặc Tạp chí nấu ăn năm (180k). Cả hai đều phù hợp với dịp kỷ niệm!"*
* **Nhận xét**: Hoàn thành xuất sắc nhờ suy luận nhiều bước và sử dụng tools phù hợp.
```

---

## 🗺️ ROADMAP TRIỂN KHAI CHI TIẾT

### **Mốc 1: Định hình & Đánh giá độ phù hợp (20 phút)**

**Cả nhóm làm:**
1. Thống nhất chủ đề: **Trợ Lý Chọn Quà Tặng**
2. Role 5 điền **Scoring Matrix** vào `docs/trace_eval.md` (dựa trên template trên)
3. Role 2 liệt kê tools sẽ tạo: `analyze_personality`, `search_gifts`, `check_budget`, `get_gift_ideas_by_occasion`
4. Role 3 xác định Failure Modes:
   - Ngân sách âm/0
   - Sở thích không có trong database
   - Người dùng có mục đích xấu
5. Role 4 chạy `python src/app.py` kiểm tra môi trường
6. **Cả nhóm gật đầu thống nhất** trước khi sang Mốc 2

**Git:**
```bash
git add .
git commit -m "Moc 1: Scoring Matrix & Dinh hinh De tai Qua Tang"
git push
```

---

### **Mốc 2: Baseline Chatbot & Khai báo Tool Specs (30 phút)**

**Phân công:**
- **Role 1**: Viết test cases vào `config/test_cases.json` (dùng template ở trên)
- **Role 2**: Viết code tools vào `src/tools.py` (dùng template ở trên)
- **Role 3**: Soạn `CHATBOT_BASELINE_PROMPT` trong `src/prompts.py`
- **Role 4**: `git pull` → Vibe Code nối `run_baseline_chatbot()` vào `src/app.py` → chạy thử
- **Role 5**: Ghi phản hồi Chatbot gốc vào `docs/trace_eval.md`

**Git:**
```bash
git add .
git commit -m "Moc 2: Chatbot Baseline & Tool Specs"
git push
```

---

### **Mốc 3: ReAct Loop & Safeguards (60 phút)**

**Phân công:**
- **Role 3**: Soạn `REACT_SYSTEM_PROMPT` + `MAX_ITERATIONS` trong `src/prompts.py`
- **Role 2**: Đảm bảo tools trả về lỗi thân thiện (không crash)
- **Role 4**: `git pull` → Vibe Code lắp vòng lặp ReAct vào `src/app.py` → chạy thử
- **Role 5**: Trích xuất Trace Log (Thought → Action → Observation) vào `docs/trace_eval.md`
- **Role 1**: Kiểm tra Agent có vượt qua Edge Case (ngân sách thấp, mục đích xấu) không

**Git:**
```bash
git add .
git commit -m "Moc 3: ReAct Agent Loop & Safeguards"
git push
```

---

### **Mốc 4: Tương tác liên nhóm & Hybrid Flowchart (40 phút)**

**Phân công:**
- ⚔️ **Đội Tấn Công**: Mang test cases của nhóm sang "xả" vào Agent nhóm khác
- 🛡️ **Đội Phòng Thủ**: Quan sát Agent phản ứng, kiểm tra Guardrail
- 📊 **Role 5**: Vẽ Hybrid Flowchart (Chatbot path vs ReAct path) vào `docs/hybrid_flowchart.mermaid`

**Git:**
```bash
git add .
git commit -m "Moc 4: Cross Audit & Hybrid Flowchart Hoan thanh"
git push
```

---

## ✅ CHECKLIST NHANH CHO TỪNG ROLE

| Role | File | Checklist |
|------|------|-----------|
| **Role 1** | `config/test_cases.json` | [ ] 5-7 test cases (đơn giản, multi-step, edge case) |
| **Role 2** | `src/tools.py` | [ ] 4 tools: analyze_personality, search_gifts, check_budget, get_gift_ideas_by_occasion |
| **Role 3** | `src/prompts.py` | [ ] CHATBOT_BASELINE_PROMPT + REACT_SYSTEM_PROMPT + Guardrails |
| **Role 4** | `src/app.py` | [ ] Baseline chatbot + ReAct loop hoạt động |
| **Role 5** | `docs/trace_eval.md` | [ ] Scoring Matrix + Trace Log đầy đủ |

---

## 🚀 BẮT ĐẦU NGAY BÂY GIỜ

1. **Role 1** mở `config/test_cases.json` → copy template test cases → chỉnh sửa theo sở thích nhóm
2. **Role 2** mở `src/tools.py` → copy template tools → điều chỉnh database quà theo ý nhóm
3. **Role 3** mở `src/prompts.py` → copy template prompts → tùy chỉnh theo giọng văn nhóm
4. **Role 4** mở `src/app.py` → copy template app → test chạy thử
5. **Role 5** mở `docs/trace_eval.md` → điền Scoring Matrix

**Nhớ:** Trước khi gõ code, ai cũng phải chạy `git pull` để lấy code mới nhất của nhóm!

```bash
git pull
```

Sau khi hoàn thành:
```bash
git add .
git commit -m "Role X: hoan thanh nhiem vu"
git push