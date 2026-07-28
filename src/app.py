"""
🚀 CORE AGENT APP (Dành cho Role 4: Core Agent Developer)
File chính ghép nối tất cả các thành phần: Tools + Prompts + Test Cases + Multi-Provider.
"""

import json
import os
import ast
import re
import sys
from dotenv import load_dotenv

# Đảm bảo import các module cùng thư mục src/ hoạt động mượt mà
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Đảm bảo in ra Tiếng Việt và Emojis không bị lỗi trên Windows Console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

# Import các thành phần từ file của Role 2, Role 3 & Multi-Provider Adapter
from tools import (
    AVAILABLE_TOOLS,
    analyze_personality,
    suggest_gifts,
    filter_gifts_by_budget,
    compare_gifts,
)
from prompts import CHATBOT_BASELINE_PROMPT, REACT_SYSTEM_PROMPT, MAX_ITERATIONS
from providers import get_llm_provider

load_dotenv()

def load_test_cases():
    """Đọc bộ test cases từ config/test_cases.json của Role 1"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config_path = os.path.join(base_dir, "config", "test_cases.json")
    
    # Fallback kiểm tra nếu file ở thư mục hiện tại
    if not os.path.exists(config_path):
        config_path = "test_cases.json"
        
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_baseline_chatbot(user_query: str, provider):
    """
    Dựng Chatbot gốc (Baseline) không có công cụ.
    """
    print(f"\n💬 [CHATBOT BASELINE] Câu hỏi: {user_query}")
    print(f"⚙️ System Prompt: {CHATBOT_BASELINE_PROMPT.strip()}")
    
    # Gọi LLM Provider thực hiện sinh câu trả lời
    response = provider.generate(user_query, system_prompt=CHATBOT_BASELINE_PROMPT)
    print(f"🤖 Chatbot trả lời:\n{response}")


def run_react_agent(user_query: str, provider):
    """
    Dựng vòng lặp ReAct Agent (Thought -> Action -> Observation) có Guardrails.
    """
    print(f"\n🤖 [REACT AGENT] Câu hỏi: {user_query}")
    tool_descriptions = "\n".join(
        f"- {name}{getattr(tool, '__signature__', '')}"
        for name, tool in AVAILABLE_TOOLS.items()
    )
    system_prompt = f"{REACT_SYSTEM_PROMPT.strip()}\n\nTools khả dụng:\n{tool_descriptions}"
    transcript = f"User: {user_query}"

    for step in range(1, MAX_ITERATIONS + 1):
        print(f"\n--- 🔄 Vòng lặp ReAct (Step {step}/{MAX_ITERATIONS}) ---")
        response = provider.generate(transcript, system_prompt=system_prompt)
        print(response)
        transcript += f"\nAssistant: {response}"

        final_match = re.search(r"Final Answer\s*:\s*(.*)", response, re.IGNORECASE | re.DOTALL)
        if final_match:
            print(f"🏁 Final Answer: {final_match.group(1).strip()}")
            return

        action_match = re.search(
            r"Action\s*:\s*([A-Za-z_]\w*)\s*(?:\[(.*?)\]|\((.*?)\))",
            response,
            re.IGNORECASE | re.DOTALL,
        )
        input_match = re.search(r"Action Input\s*:\s*(.+)", response, re.IGNORECASE | re.DOTALL)
        if not action_match and not input_match:
            transcript += "\nObservation: Không tìm thấy Action hợp lệ. Hãy dùng đúng định dạng Action hoặc Final Answer."
            continue

        if action_match:
            tool_name = action_match.group(1)
            raw_input = action_match.group(2) if action_match.group(2) is not None else action_match.group(3)
        else:
            tool_name_match = re.search(r"Action\s*:\s*([A-Za-z_]\w*)", response, re.IGNORECASE)
            tool_name = tool_name_match.group(1) if tool_name_match else ""
            raw_input = input_match.group(1).strip()

        tool = AVAILABLE_TOOLS.get(tool_name)
        if tool is None:
            observation = f"Tool không tồn tại: {tool_name}. Các tool hợp lệ: {', '.join(AVAILABLE_TOOLS)}"
        else:
            try:
                parsed = ast.literal_eval(raw_input.strip()) if raw_input.strip() else []
            except (SyntaxError, ValueError):
                parsed = raw_input.strip()

            if isinstance(parsed, dict):
                args, kwargs = [], parsed
            elif isinstance(parsed, (list, tuple)):
                args, kwargs = list(parsed), {}
            else:
                args, kwargs = [parsed], {}

            try:
                observation = tool(*args, **kwargs)
            except Exception as exc:
                observation = f"Lỗi khi gọi tool {tool_name}: {exc}"

        print(f"👁️ Observation: {observation}")
        transcript += f"\nObservation: {observation}"

    print(f"🛡️ GUARDRAIL TRIGGERED: Đã đạt giới hạn tối đa {MAX_ITERATIONS} bước. Ngắt lặp an toàn!")


if __name__ == "__main__":
    print("==================================================")
    print("🏫 ĐẠI HỌC VINUNI - BÀI LAB 3: CHATBOT VS REACT AGENT")
    print("==================================================")
    
    # Khởi tạo Multi-Provider LLM Adapter (Đọc từ biến môi trường LLM_PROVIDER)
    provider = get_llm_provider()
    model_name = getattr(provider, "model_name", "Offline Mock Mode")
    print(f"🔌 LLM Provider đang hoạt động: {provider.__class__.__name__} (Model: {model_name})")
    
    tests = load_test_cases()
    print(f"✅ Đã tải thành công {len(tests)} Test Cases từ config/test_cases.json\n")
    
    # Chạy thử câu test số 3
    
    
    print("--- DEMO 1: CHẠY TRÊN CHATBOT BASELINE ---")
    for test in tests:
        print(f"\n--- Test Case {test['id']}: {test['category']} ---")
        run_baseline_chatbot(test["question"], provider)

    # Chạy ReAct Agent trên một test case multi-step để quan sát
    # Thought -> Action -> Observation và cơ chế giới hạn vòng lặp.
    react_test = next(
        (test for test in tests if "Multi-step" in test.get("category", "")),
        tests[0],
    )
    print("\n--- DEMO 2: CHẠY TRÊN REACT AGENT ---")
    print(f"\n--- Test Case {react_test['id']}: {react_test['category']} ---")
    run_react_agent(react_test["question"], provider)
    
