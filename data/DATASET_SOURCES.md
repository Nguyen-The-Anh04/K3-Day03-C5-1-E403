# Dataset Sources – Personality-Aware Gift Assistant

## Kiến trúc dữ liệu

Không có một dataset công khai phổ biến nào đồng thời chứa Big Five, tuổi, nghề nghiệp,
sở thích, nhu cầu, giá, dị ứng, deadline giao và nhãn phù hợp giữa người nhận với món quà.
Project dùng kiến trúc kết hợp:

1. IPIP/Big Five để tham khảo bảng hỏi và biểu diễn OCEAN: https://ipip.ori.org/
2. Big Five Personality Test để tham khảo cấu trúc dữ liệu tính cách quy mô lớn:
   https://www.kaggle.com/datasets/tunguz/big-five-personality-test
3. UCI Online Retail để tham khảo cấu trúc sản phẩm/giao dịch:
   https://archive.ics.uci.edu/dataset/352/online+retail
4. Dataset synthetic có kiểm soát trong project để đủ trường cho tool và test.

## Các file v2

| File | Số dòng | Vai trò |
|---|---:|---|
| `gift_catalog_v2_1260.csv` | 1.260 | Danh mục quà đa tuổi, nghề, sở thích, nhu cầu, giá và an toàn |
| `recipient_profiles_synthetic_600.csv` | 600 | Hồ sơ người nhận giả lập |
| `gift_profile_match_examples_4800.csv` | 4.800 | Cặp profile–gift có điểm và lý do |
| `gift_dataset_role1_v2.xlsx` | Nhiều sheet | Bản Excel lọc/thống kê/bàn giao |

## Lưu ý

Giá, rating, tồn kho và thời gian giao là synthetic phục vụ học tập; không phải dữ liệu
thương mại thời gian thực. Dataset không chứa PII thật.
