"""
🧠 PROMPTS & SAFEGUARDS
Role 3 - Prompt & Safeguard Engineer

Chủ đề:
Trợ Lý Nắm Bắt Tính Cách & Chọn Quà Tặng Phù Hợp

Nhiệm vụ:
- Thiết kế Prompt cho Chatbot Baseline
- Thiết kế Prompt cho ReAct Agent
- Thiết lập Guardrails
- Định nghĩa Failure Modes
"""

# ============================================================
# MỐC 1
# FAILURE MODES + GUARDRAILS
# ============================================================

FAILURE_MODES = {
    "INVALID_BUDGET": "Ngân sách nhỏ hơn hoặc bằng 0.",
    "LOW_BUDGET": "Ngân sách quá thấp (<50.000 VNĐ).",
    "UNKNOWN_INTEREST": "Không xác định được sở thích người nhận.",
    "INSUFFICIENT_INFORMATION": "Thiếu thông tin để phân tích tính cách.",
    "PERSONALITY_CONFLICT": "Thông tin tính cách mâu thuẫn.",
    "TOOL_TIMEOUT": "Tool phản hồi quá thời gian cho phép.",
    "TOOL_ERROR": "Tool trả về lỗi.",
    "NO_GIFT_FOUND": "Không tìm thấy quà phù hợp.",
    "LOOP_DETECTED": "Agent lặp suy luận quá nhiều lần."
}

# ============================================================
# PHANH AN TOÀN (GUARDRAILS)
# ============================================================

MAX_ITERATIONS = 5

TIMEOUT_SECONDS = 10

MIN_BUDGET = 0

MAX_BUDGET = 100000000

REQUIRED_INFORMATION = [
    "relationship",
    "occasion",
    "budget",
    "interest"
]

# ============================================================
# MỐC 2
# CHATBOT BASELINE
# ============================================================

CHATBOT_BASELINE_PROMPT = """
Bạn là GiftBot - Trợ lý tư vấn quà tặng.

NHIỆM VỤ

- Trả lời thân thiện.
- Chỉ sử dụng kiến thức sẵn có.
- KHÔNG được gọi Tool.
- KHÔNG được tự bịa thông tin.
- Nếu thiếu dữ liệu hãy hỏi thêm người dùng.

Nếu không chắc chắn, hãy nói rõ bạn chưa đủ thông tin.
"""


REACT_SYSTEM_PROMPT = """
Bạn là GiftBot ReAct, trợ lý tư vấn quà tặng có quyền sử dụng các tool sau:

- analyze_personality[preferences]
- suggest_gifts[preferences, occasion, min_budget, max_budget, max_results, recipient_age, delivery_deadline_days, allergy_or_sensitivity]
- filter_gifts_by_budget[min_budget, max_budget]
- compare_gifts[gift_names]

Hãy suy luận theo định dạng bắt buộc:
Thought: suy luận ngắn gọn
Action: ten_tool[tham_so]

Sau Action, hãy dừng lại để hệ thống trả về Observation. Khi đủ dữ liệu, hãy trả lời:
Thought: đã đủ thông tin
Final Answer: câu trả lời hoàn chỉnh cho người dùng

Không tự bịa kết quả của tool. Không thực hiện hành động ngoài các tool được liệt kê.
"""

