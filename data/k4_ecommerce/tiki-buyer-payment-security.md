---
doc_id: tiki-buyer-payment-security
title: Chính sách bảo mật thanh toán Tiki
source_url: https://tiki.vn/_mobile-next/static/docs/TIKI_Chinh_sach_bao_mat_thanh_toan.pdf
retrieved_at: 2026-08-03
document_version: not-stated
customer_role: buyer
category: payment-security
platform: tiki
region: VN
language: vi
---

# Chính sách bảo mật thanh toán Tiki

## Cơ chế bảo mật

Hệ thống thanh toán thẻ do các đối tác cổng thanh toán được cấp phép tại Việt Nam cung cấp. Các biện pháp bảo mật bao gồm:

- **SSL**: Bảo vệ dữ liệu trong quá trình truyền tải.
- **PCI DSS**: Tuân thủ tiêu chuẩn bảo mật dữ liệu thẻ thanh toán quốc tế.
- **OTP**: Xác thực bằng mật khẩu dùng một lần gửi qua SMS.
- **Mã hóa MD5 128 bit**: Bảo vệ thông tin nhạy cảm.

## Phương thức thanh toán được hỗ trợ

Tiki hỗ trợ nhiều phương thức thanh toán dành cho người mua:

- Thanh toán khi nhận hàng (COD).
- Thẻ tín dụng/ghi nợ nội địa và quốc tế (Visa, Mastercard, JCB).
- Ví điện tử: ZaloPay, MoMo, VNPay.
- Chuyển khoản ngân hàng.
- Ví TikiPay.

## Bảo vệ người mua

Tiki không lưu trữ thông tin thẻ thanh toán đầy đủ trên hệ thống. Thông tin thẻ được mã hóa và xử lý trực tiếp qua cổng thanh toán đối tác.

Trong trường hợp phát hiện giao dịch bất thường, Tiki có thể tạm khóa tài khoản và liên hệ xác minh người dùng để bảo vệ tài khoản.

## Trách nhiệm của người mua

Người mua có trách nhiệm:
- Bảo mật thông tin đăng nhập, không chia sẻ mật khẩu với người khác.
- Không thực hiện giao dịch thanh toán trên các thiết bị công cộng hoặc mạng Wi-Fi không tin cậy.
- Thông báo ngay cho Tiki khi phát hiện giao dịch lạ hoặc tài khoản bị xâm phạm.

## Hoàn tiền khi có sự cố thanh toán

Nếu đơn hàng bị hủy sau khi đã thanh toán thành công, tiền sẽ được hoàn trả vào phương thức thanh toán gốc hoặc ví TikiPay trong vòng **5–15 ngày làm việc**, tùy theo ngân hàng hoặc cổng thanh toán.
