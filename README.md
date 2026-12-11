# x_lot_fine_weight – Khối lượng tinh theo lô (Odoo 19 Community)

## Chức năng
Thêm vào lô/serial (`stock.lot`):

| Trường | Kỹ thuật | Ghi chú |
|---|---|---|
| Khối lượng tịnh (g) | `net_weight`, 4 chữ số thập phân | không được âm |
| Hàm lượng (%) | `purity`, 2 chữ số thập phân | 0 – 100; chỉ nhóm **Quản lý hàm lượng** được nhập/sửa |
| Khối lượng tinh (g) | `fine_weight`, tự tính, lưu CSDL, chỉ đọc | = khối lượng tịnh × hàm lượng ÷ 100 |

- Giá trị sai bị chặn với thông báo tiếng Việt (`ValidationError`).
- Nhóm **Quản lý hàm lượng** (mục *Hàm lượng kim loại quý* trên hồ sơ người dùng) kế thừa *Tồn kho / Người dùng*. Người dùng kho khác chỉ xem được hàm lượng; quyền được kiểm tra cả ở giao diện lẫn máy chủ (`create`/`write`), nên import hay sửa hàng loạt cũng bị chặn.
- Ba trường hiển thị trên danh sách và biểu mẫu lô; cột khối lượng tinh có tổng ở cuối danh sách.
- Thay đổi khối lượng tịnh / hàm lượng được ghi vào lịch sử (chatter) của lô.
- Khi cài, tài khoản `admin` được thêm sẵn vào nhóm Quản lý hàm lượng.

## Cài đặt
1. Chép thư mục `x_lot_fine_weight` vào một thư mục addons, ví dụ `/opt/custom_addons`.
2. Cài:
   ```bash
   ./odoo-bin -d <db> --addons-path=addons,/opt/custom_addons -i x_lot_fine_weight --stop-after-init
   ```
   hoặc bật chế độ nhà phát triển → *Ứng dụng* → *Cập nhật danh sách ứng dụng* → tìm `x_lot_fine_weight` → *Kích hoạt*.
3. Nâng cấp: thay `-i` bằng `-u x_lot_fine_weight`.

## Chạy kiểm thử
```bash
./odoo-bin -d <db_test> --addons-path=addons,/opt/custom_addons \
    -i x_lot_fine_weight --test-tags /x_lot_fine_weight --stop-after-init
```
Kết quả mong đợi: `0 failed, 0 error(s) of 4 tests`.
Kiểm thử gồm: công thức, ca biên hàm lượng 0 và 100, chặn giá trị sai (hàm lượng âm/ > 100, khối lượng âm), phân quyền sửa hàm lượng.
