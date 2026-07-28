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

