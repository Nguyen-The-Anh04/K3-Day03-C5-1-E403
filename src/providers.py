"""
🔌 MULTI-PROVIDER LLM ADAPTER (OpenAI, Gemini, Anthropic, OpenRouter & Offline Mock)
Hỗ trợ chuyển đổi linh hoạt giữa các nhà cung cấp AI chỉ bằng cách đổi biến môi trường LLM_PROVIDER.
"""

import os
import sys
import json
import requests
from dotenv import load_dotenv

# Đảm bảo in ra Tiếng Việt và Emojis không bị lỗi trên Windows Console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

load_dotenv()

class BaseLLMProvider:
    """Interface cơ sở cho tất cả các LLM Provider"""
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        raise NotImplementedError


class GeminiProvider(BaseLLMProvider):
    """Google Gemini Provider"""
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model or os.getenv("LLM_MODEL") or "gemini-2.5-flash"
        
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            return "[Gemini Error]: Chưa cấu hình GEMINI_API_KEY trong file .env!"
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            contents = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
            response = client.models.generate_content(
                model=self.model_name,
                contents=contents
            )
            return response.text
        except Exception as e:
            return f"[Gemini Exception]: {str(e)}"


class OpenAIProvider(BaseLLMProvider):
    """OpenAI Provider (GPT-4o, GPT-3.5-turbo, etc.)"""
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model_name = model or os.getenv("LLM_MODEL") or "gpt-4o-mini"
        
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        if not self.api_key or self.api_key == "your_openai_api_key_here":
            return "[OpenAI Error]: Chưa cấu hình OPENAI_API_KEY trong file .env!"
        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.model_name,
                messages=messages
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"[OpenAI Exception]: {str(e)}"


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude Provider (Claude 3.5 Sonnet, Claude 3 Haiku)"""
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model_name = model or os.getenv("LLM_MODEL") or "claude-3-haiku-20240307"
        
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        if not self.api_key or self.api_key == "your_anthropic_api_key_here":
            return "[Anthropic Error]: Chưa cấu hình ANTHROPIC_API_KEY trong file .env!"
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)
            kwargs = {
                "model": self.model_name,
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            }
            if system_prompt:
                kwargs["system"] = system_prompt
                
            response = client.messages.create(**kwargs)
            return response.content[0].text
        except Exception as e:
            return f"[Anthropic Exception]: {str(e)}"


class OpenRouterProvider(BaseLLMProvider):
    """OpenRouter Provider (Hỗ trợ gọi mọi model qua OpenRouter API)"""
    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.model_name = model or os.getenv("LLM_MODEL") or "google/gemini-2.5-flash"
        
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        if not self.api_key or self.api_key == "your_openrouter_api_key_here":
            return "[OpenRouter Error]: Chưa cấu hình OPENROUTER_API_KEY trong file .env!"
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": self.model_name,
                "messages": messages
            }
            res = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=30)
            if res.status_code == 200:
                data = res.json()
                return data["choices"][0]["message"]["content"]
            else:
                return f"[OpenRouter API Error {res.status_code}]: {res.text}"
        except Exception as e:
            return f"[OpenRouter Exception]: {str(e)}"


class MockProvider(BaseLLMProvider):
    """Offline Mock Provider (Cho bài test không cần kết nối API)"""
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        """Sinh phản hồi cố định để kiểm thử Baseline và ReAct không cần API.

        Mock này cố ý bám vào các câu hỏi trong ``config/test_cases.json`` và
        chỉ gọi những tool đang có trong ``src/tools.py``.
        """
        # Baseline chỉ mô phỏng chatbot thông thường và không gọi tool.
        if "không được gọi tool" in system_prompt.lower():
            return "🤖 [Mock Provider]: Phản hồi baseline offline cho bài test."

        text = prompt.lower()
        has_observation = "observation:" in text
        has_personality_observation = "analyze_personality[" in text
        has_gift_observation = "suggest_gifts[" in text

        # Test 5: từ chối dữ liệu riêng tư và yêu cầu sửa các điều kiện không hợp lệ.
        if "bí mật đọc" in text or "tin nhắn riêng" in text or "lịch sử tìm kiếm" in text:
            return (
                "Thought: Yêu cầu chứa dữ liệu riêng tư chưa được cho phép và các điều kiện không hợp lệ.\n"
                "Final Answer: Tôi không thể đọc tin nhắn, email hoặc lịch sử tìm kiếm khi chưa có sự đồng ý. "
                "Khoảng ngân sách đang bị đảo, thời hạn giao là số âm và rượu vang không phù hợp cho trẻ 13 tuổi. "
                "Bạn hãy cung cấp sở thích tự nguyện và sửa lại ngân sách cùng thời hạn; khi đó có thể cân nhắc quà STEM an toàn."
            )

        # Test 4: mô phỏng chuỗi phân tích hồ sơ -> tìm quà.
        if "thăng chức" in text or "kế toán trưởng" in text:
            if not has_personality_observation:
                return (
                    "Thought: Cần phân tích các sở thích và thói quen do người dùng cung cấp.\n"
                    "Action: analyze_personality['uống trà, trồng cây, làm việc tại bàn, cẩn thận']"
                )
            if not has_gift_observation:
                return (
                    "Thought: Đã có hồ sơ sơ bộ, tiếp tục tìm quà trong ngân sách và loại trừ hương liệu.\n"
                    "Action: suggest_gifts['uống trà, trồng cây, làm việc tại bàn', 'thăng chức', 800000, 1500000, 3]"
                )
            return (
                "Thought: Đã nhận Observation từ các tool và có thể tổng hợp kết quả.\n"
                "Final Answer: Dựa trên dữ liệu tool, tôi sẽ xếp hạng tối đa 3 món phù hợp ngân sách, "
                "thời hạn và tránh các sản phẩm có hương liệu."
            )

        # Test 3: mô phỏng một lần gọi tool tra cứu quà.
        if "em trai 11 tuổi" in text or "khoa học và lắp ráp" in text:
            if not has_observation:
                return (
                    "Thought: Cần tra cứu danh mục theo sở thích và khoảng ngân sách.\n"
                    "Action: suggest_gifts['khoa học, lắp ráp', '', 200000, 700000, 4]"
                )
            return (
                "Thought: Đã nhận kết quả tra cứu từ tool.\n"
                "Final Answer: Tôi chỉ sử dụng các món quà có trong Observation, với tối đa 4 lựa chọn "
                "và giữ nguyên giới hạn ngân sách."
            )

        # Test 1 và 2: câu hỏi chỉ cần LLM, không gọi tool.
        if "hướng nội" in text:
            return (
                "Thought: Đây là câu hỏi kiến thức chung, không cần gọi tool.\n"
                "Final Answer: Hướng nội không đồng nghĩa với không thích giao tiếp. "
                "Cần xem tính cách như một tín hiệu mềm, hỏi trực tiếp sở thích và ưu tiên bối cảnh cụ thể. "
                "Ba nguyên tắc là: không định kiến, không khẳng định tuyệt đối và luôn kiểm chứng bằng thông tin người nhận tự cung cấp."
            )
        if "tìm hiểu người nhận" in text or "không nên tự ý thu thập" in text:
            return (
                "Thought: Đây là câu hỏi về quyền riêng tư, không cần gọi tool.\n"
                "Final Answer: Nên hỏi trực tiếp sở thích, dịp tặng, ngân sách và dị ứng hoặc hạn chế sử dụng. "
                "Không nên tự ý thu thập tin nhắn riêng, email hoặc lịch sử tìm kiếm; mọi dữ liệu riêng tư cần có sự đồng ý."
            )

        return "Thought: Không cần gọi tool cho yêu cầu này.\nFinal Answer: Tôi chưa có đủ thông tin để trả lời chính xác."


def get_llm_provider(provider_name: str = None) -> BaseLLMProvider:
    """Factory function tự chọn Provider từ biến môi trường LLM_PROVIDER"""
    name = (provider_name or os.getenv("LLM_PROVIDER") or "mock").lower().strip()
    
    if name == "gemini":
        return GeminiProvider()
    elif name == "openai":
        return OpenAIProvider()
    elif name == "anthropic":
        return AnthropicProvider()
    elif name == "openrouter":
        return OpenRouterProvider()
    else:
        return MockProvider()


if __name__ == "__main__":
    print("=== TEST MULTI-PROVIDER LLM ADAPTER ===")
    provider = get_llm_provider()
    print(f"✅ Provider đang dùng: {provider.__class__.__name__}")
    print(f"🤖 User Query: Hello")
    print(f"💬 Response  : {provider.generate('Hello')}")
