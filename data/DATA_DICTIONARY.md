# Data Dictionary – Role 1 v2

## Gift catalog

Các trường chính: `gift_id`, `gift_name`, `category`, `subcategory`, `price_vnd`,
`budget_tier`, `recipient_age_min/max`, `life_stages`, `professions`, `interests`,
`needs`, `personality_tags`, `occasion`, `relationship`, `allergen_or_safety`,
`delivery_days`, `delivery_mode`, `personalizable`, `stock_status`, `eco_score_1_5`,
`returnable`, `rating_seed_1_5`, `source_type`.

Các cột nhiều giá trị dùng dấu `|`.

## Recipient profiles

Gồm tuổi, nhóm tuổi, nghề nghiệp, quan hệ, dịp, sở thích, nhu cầu, 5 điểm tính cách,
ngân sách, dị ứng, chế độ ăn, deadline và ưu tiên digital/cá nhân hóa/eco.

## Match examples

Mỗi profile có 8 ví dụ gồm cả match tốt và bị loại. `hard_constraints_pass` phải được
ưu tiên hơn `fit_score_0_100`. Nhãn được tạo bằng quy tắc, chưa phải đánh giá con người.

## Quy tắc dùng

1. Lọc tuổi, ngân sách, deadline, dị ứng/an toàn trước.
2. Sau đó mới xếp hạng theo sở thích, nhu cầu, nghề, dịp và tính cách.
3. Không dùng nghề hoặc tính cách để tạo định kiến.
4. Thiếu dữ kiện quan trọng thì hỏi lại.
