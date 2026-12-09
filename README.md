# Kho tiện ích

Danh mục gói cài thêm cho app. App đọc `index.json` ở nhánh `main` qua
`https://raw.githubusercontent.com/tlisofa-advisor/kho-tien-ich/main/index.json`.

Cấu trúc:

- `index.json`: danh mục gói (định dạng `javis-pack-index`, phiên bản 1).
- `packs/<id>/`: mã nguồn từng gói, có `javis-pack.yaml` ở gốc.
- `dist/<id>-<version>.zip`: tệp phát hành, khai trong `index.json` bằng đường dẫn tương đối.

Mỗi gói ghi giấy phép riêng trong `javis-pack.yaml` (trường `license`). Gói nào chép từ nguồn
ngoài thì giữ nguyên thông báo bản quyền gốc trong thư mục của gói đó.
