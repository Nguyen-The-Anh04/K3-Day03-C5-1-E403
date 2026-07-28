"""Các tool cho đề tài Trợ lý chọn quà tặng.

Role 2 phụ trách file này. Dữ liệu quà tặng được đọc từ
``data/gift_catalog_v2_1260.csv`` để Agent có thể phân tích và tra cứu.
"""

import csv
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List


CATALOG_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "gift_catalog_v2_1260.csv"
)


def _load_catalog() -> List[Dict[str, Any]]:
    """Đọc danh mục quà CSV và chuẩn hóa các cột nhiều giá trị."""
    try:
        with CATALOG_PATH.open("r", encoding="utf-8-sig", newline="") as file:
            rows = csv.DictReader(file)
            catalog = []
            for row in rows:
                item = dict(row)
                item["name"] = item.get("gift_name", "")
                item["price_vnd"] = int(float(item.get("price_vnd", 0) or 0))
                for field in ("recipient_age_min", "recipient_age_max", "delivery_days"):
                    try:
                        item[field] = int(float(item.get(field, 0) or 0))
                    except (TypeError, ValueError):
                        item[field] = 0
                for field in (
                    "life_stages", "professions", "interests", "needs",
                    "personality_tags", "occasion", "relationship",
                ):
                    item[field] = [
                        value.strip()
                        for value in (item.get(field, "") or "").split("|")
                        if value.strip()
                    ]
                item["occasions"] = item.get("occasion", [])
                item["traits"] = item.get("personality_tags", [])
                catalog.append(item)
        return catalog
    except (OSError, ValueError, csv.Error):
        return []


GIFT_CATALOG = _load_catalog()


def _normalize(value: Any) -> str:
    """Chuẩn hóa chuỗi để tìm kiếm không phân biệt hoa thường và dấu tiếng Việt."""
    text = str(value or "").lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(char for char in text if unicodedata.category(char) != "Mn")
    return text.replace("đ", "d")


def _as_text(value: Any) -> str:
    """Chuyển danh sách hoặc giá trị đơn thành chuỗi tìm kiếm."""
    if isinstance(value, list):
        return " ".join(str(item) for item in value)
    return str(value or "")


def _contains_phrase(text: str, phrase: str) -> bool:
    """Kiểm tra cụm từ độc lập, tránh khớp nhầm một phần của từ khác."""
    return bool(re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text))


def _expand_query(value: Any) -> str:
    """Bổ sung tag tiếng Anh tương ứng với các cách hỏi tiếng Việt phổ biến."""
    text = _normalize(value)
    aliases = {
        "doc sach": "reading",
        "khoa hoc": "science",
        "lap rap": "assembly diy",
        "viet lach": "writing",
        "lap ke hoach": "planning organization productivity",
        "hoc tap": "learning education productivity",
        "nghe thuat": "art creative",
        "thu cong": "craft diy",
        "cong nghe": "technology tech",
        "may tinh": "technology computer",
        "am nhac": "music",
        "du lich": "travel outdoor",
        "nau an": "cooking food",
        "the thao": "sports outdoor",
        "cham soc ban than": "self-care wellness",
        "thu gian": "relaxation meditation",
        "trang tri": "home_decor decor",
        "thoi trang": "fashion",
        "suc khoe": "health wellness",
        "sinh nhat": "birthday",
        "tot nghiep": "graduation",
        "ky niem": "anniversary",
        "qua cam on": "thank_you",
        "tan gia": "housewarming",
        "cong viec moi": "new_job",
        "huong lieu": "fragrance",
        "di ung huong lieu": "fragrance",
    }
    expanded = [text]
    for vietnamese, english in aliases.items():
        if _contains_phrase(text, vietnamese):
            expanded.append(english)
    return " ".join(expanded)


def _format_gift(gift: Dict[str, Any]) -> str:
    """Định dạng một món quà cho phần Observation của Agent."""
    return (
        f"- {gift.get('gift_id', '')} | {gift['name']} | "
        f"{gift['price_vnd']:,} VNĐ | {gift.get('category', '')} | "
        f"Giao: {gift.get('delivery_days', '?')} ngày\n"
        f"  Sở thích: {', '.join(gift.get('interests', []))}. "
        f"Nhu cầu: {', '.join(gift.get('needs', []))}.\n"
        f"  {gift.get('description', '')}"
    )


def analyze_personality(preferences: str) -> str:
    """Phân tích sở thích thành nhóm tính cách đơn giản.

    Không dùng tool này để chẩn đoán tâm lý hoặc suy đoán thuộc tính nhạy cảm.

    Args:
        preferences: Mô tả tự do về sở thích, thói quen và hoạt động người nhận.

    Returns:
        Nhóm tính cách có điểm phù hợp và các sở thích đã nhận diện.
    """
    if not isinstance(preferences, str) or not preferences.strip():
        return "LỖI: Cần cung cấp sở thích hoặc thói quen của người nhận."

    text = _expand_query(preferences)
    trait_keywords = {
        "thực tế": ["thuc te", "tien dung", "di lam", "hoc tap", "ngan nap", "cong viec"],
        "sáng tạo": ["sang tao", "ve", "nghe thuat", "thu cong", "diy", "thiet ke"],
        "năng động": ["nang dong", "the thao", "du lich", "di chuyen", "ngoai troi"],
        "tinh tế": ["tinh te", "toi gian", "thoi trang", "trang tri", "dep"],
        "thích thư giãn": ["thu gian", "doc sach", "self-care", "self care", "o nha", "nen thom"],
        "tình cảm": ["tinh cam", "ky niem", "lang man", "qua tang", "anh"],
        "ham học hỏi": ["doc sach", "hoc", "nghien cuu", "lich su", "kinh doanh"],
        "yêu công nghệ": ["cong nghe", "may tinh", "lap trinh", "game", "am nhac", "tai nghe"],
        "quan tâm sức khỏe": ["suc khoe", "yoga", "chay bo", "tap gym", "dinh duong", "an lanh manh"],
    }

    scores = {
        trait: sum(1 for keyword in keywords if _contains_phrase(text, _normalize(keyword)))
        for trait, keywords in trait_keywords.items()
    }
    matched_interests = sorted(
        {
            interest
            for gift in GIFT_CATALOG
            for interest in gift.get("interests", [])
            if _contains_phrase(text, _normalize(interest))
        }
    )
    positive_scores = [(trait, score) for trait, score in scores.items() if score > 0]
    positive_scores.sort(key=lambda item: item[1], reverse=True)

    if not positive_scores:
        return (
            "Chưa đủ dữ liệu để xác định nhóm tính cách. "
            "Hãy hỏi thêm về sở thích, hoạt động thường làm hoặc phong cách của người nhận."
        )

    traits = ", ".join(trait for trait, _ in positive_scores[:3])
    interests = ", ".join(matched_interests) if matched_interests else "chưa nhận diện rõ"
    return f"Nhóm đặc điểm có thể phù hợp: {traits}. Sở thích nhận diện: {interests}."


def filter_gifts_by_budget(min_budget: int = 0, max_budget: int = 2_000_000) -> str:
    """Lọc các món quà nằm trong khoảng ngân sách.

    Args:
        min_budget: Ngân sách tối thiểu, tính bằng VNĐ.
        max_budget: Ngân sách tối đa, tính bằng VNĐ.

    Returns:
        Danh sách món quà phù hợp hoặc thông báo lỗi.
    """
    if not isinstance(min_budget, (int, float)) or not isinstance(max_budget, (int, float)):
        return "LỖI: Ngân sách phải là số nguyên hoặc số thực tính bằng VNĐ."
    if min_budget < 0 or max_budget < 0:
        return "LỖI: Ngân sách không thể là số âm."
    if min_budget > max_budget:
        return "LỖI: Ngân sách tối thiểu không được lớn hơn ngân sách tối đa."
    if not GIFT_CATALOG:
        return "LỖI: Không đọc được dữ liệu danh mục quà tặng."

    matches = [
        gift for gift in GIFT_CATALOG
        if min_budget <= gift.get("price_vnd", -1) <= max_budget
    ]
    if not matches:
        return f"Không tìm thấy món quà trong khoảng {min_budget:,.0f}–{max_budget:,.0f} VNĐ."
    return (
        f"Tìm thấy {len(matches)} món quà trong khoảng ngân sách "
        f"{min_budget:,.0f}–{max_budget:,.0f} VNĐ:\n"
        + "\n".join(_format_gift(gift) for gift in matches)
    )


def suggest_gifts(
    preferences: str = "",
    occasion: str = "",
    min_budget: int = 0,
    max_budget: int = 2_000_000,
    max_results: int = 5,
    recipient_age: int = 0,
    delivery_deadline_days: int = 0,
    allergy_or_sensitivity: str = "",
) -> str:
    """Đề xuất quà theo sở thích, dịp tặng và ngân sách.

    Args:
        preferences: Sở thích hoặc mô tả ngắn về người nhận.
        occasion: Dịp tặng, ví dụ sinh nhật hoặc tốt nghiệp.
        min_budget: Ngân sách tối thiểu bằng VNĐ.
        max_budget: Ngân sách tối đa bằng VNĐ.
        max_results: Số lượng gợi ý tối đa.
        recipient_age: Tuổi người nhận; dùng 0 nếu chưa biết.
        delivery_deadline_days: Số ngày tối đa cần giao; dùng 0 nếu chưa biết.
        allergy_or_sensitivity: Dị ứng hoặc nhạy cảm cần loại trừ.

    Returns:
        Các món quà được xếp theo mức độ phù hợp.
    """
    if not isinstance(preferences, str) or not preferences.strip():
        return "LỖI: Cần biết ít nhất một số sở thích của người nhận."
    if not isinstance(max_results, int) or max_results <= 0:
        return "LỖI: max_results phải là số nguyên dương."
    if not isinstance(min_budget, (int, float)) or not isinstance(max_budget, (int, float)):
        return "LỖI: Ngân sách phải là số."
    if min_budget < 0 or max_budget < 0 or min_budget > max_budget:
        return "LỖI: Khoảng ngân sách không hợp lệ."
    if not isinstance(recipient_age, (int, float)) or recipient_age < 0:
        return "LỖI: Tuổi người nhận không hợp lệ."
    if not isinstance(delivery_deadline_days, (int, float)) or delivery_deadline_days < 0:
        return "LỖI: Deadline giao hàng không hợp lệ."

    preference_text = _expand_query(preferences)
    occasion_text = _expand_query(occasion)
    safety_text = _expand_query(allergy_or_sensitivity)
    scored = []

    for gift in GIFT_CATALOG:
        price = gift.get("price_vnd", -1)
        if not min_budget <= price <= max_budget:
            continue
        if recipient_age and not (
            gift.get("recipient_age_min", 0) <= recipient_age <= gift.get("recipient_age_max", 999)
        ):
            continue
        if delivery_deadline_days and gift.get("delivery_days", 999999) > delivery_deadline_days:
            continue
        if safety_text:
            safety_values = " ".join(
                gift.get("allergen_or_safety", []) + gift.get("contraindications", [])
            )
            safety_values = _normalize(safety_values)
            if safety_values not in ("", "none") and _contains_phrase(safety_text, safety_values):
                continue
            if safety_values not in ("", "none") and any(
                _contains_phrase(safety_text, value)
                for value in safety_values.split()
                if len(value) > 2
            ):
                continue

        searchable_interests = [_normalize(item) for item in gift.get("interests", [])]
        searchable_traits = [
            _normalize(item) for item in gift.get("personality_tags", [])
        ]
        searchable_needs = [_normalize(item) for item in gift.get("needs", [])]
        searchable_occasions = [_normalize(item) for item in gift.get("occasions", [])]
        score = sum(2 for item in searchable_interests if _contains_phrase(preference_text, item))
        score += sum(1 for item in searchable_traits if _contains_phrase(preference_text, item))
        score += sum(1 for item in searchable_needs if _contains_phrase(preference_text, item))
        if occasion_text and any(_contains_phrase(occasion_text, item) for item in searchable_occasions):
            score += 2
        if score > 0:
            scored.append((score, gift))

    scored.sort(key=lambda item: (-item[0], item[1].get("price_vnd", 0)))
    matches = [gift for _, gift in scored[:max_results]]
    if not matches:
        return (
            "Chưa tìm thấy món quà đủ phù hợp. Hãy thử mở rộng ngân sách "
            "hoặc cung cấp thêm sở thích, dịp tặng của người nhận."
        )

    return "Gợi ý quà tặng:\n" + "\n".join(_format_gift(gift) for gift in matches)


def compare_gifts(gift_names: str) -> str:
    """So sánh từ 2 đến 4 món quà theo tên hoặc mã.

    Args:
        gift_names: Tên hoặc mã quà, phân cách bằng dấu phẩy.

    Returns:
        Bảng so sánh dạng văn bản.
    """
    if not isinstance(gift_names, str) or not gift_names.strip():
        return "LỖI: Cần cung cấp ít nhất hai tên hoặc mã món quà, phân cách bằng dấu phẩy."

    requested = [item.strip() for item in re.split(r"[,;]", gift_names) if item.strip()]
    if len(requested) < 2:
        return "LỖI: Cần cung cấp ít nhất hai món quà để so sánh."
    if len(requested) > 4:
        return "LỖI: Chỉ nên so sánh tối đa 4 món quà mỗi lần."

    selected = []
    missing = []
    for item in requested:
        normalized_item = _normalize(item)
        gift = next(
            (
                candidate for candidate in GIFT_CATALOG
                if normalized_item == _normalize(candidate.get("gift_id"))
                or normalized_item == _normalize(candidate.get("name"))
            ),
            None,
        )
        if gift:
            selected.append(gift)
        else:
            missing.append(item)

    if missing:
        return "Không tìm thấy món quà: " + ", ".join(missing)
    if len(selected) < 2:
        return "LỖI: Cần ít nhất hai món quà hợp lệ để so sánh."

    lines = ["So sánh quà tặng:", "Tên | Giá | Danh mục | Sở thích phù hợp"]
    lines.append("--- | ---: | --- | ---")
    for gift in selected:
        lines.append(
            f"{gift['name']} | {gift['price_vnd']:,} VNĐ | "
            f"{gift['category']} | {', '.join(gift.get('interests', []))}"
        )
    return "\n".join(lines)


# Danh sách tool được đăng ký để Agent có thể lựa chọn và gọi.
AVAILABLE_TOOLS = {
    "analyze_personality": analyze_personality,
    "suggest_gifts": suggest_gifts,
    "filter_gifts_by_budget": filter_gifts_by_budget,
    "compare_gifts": compare_gifts,
}
