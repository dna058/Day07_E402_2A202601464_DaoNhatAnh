---
doc_id: tiki-buyer-payment-security
title: "Chính sách bảo mật thanh toán Tiki"
source_url: https://tiki.vn/_mobile-next/static/docs/TIKI_Chinh_sach_bao_mat_thanh_toan.pdf
retrieved_at: 2026-08-03
document_version: "not-stated"
customer_role: buyer
category: payment-security
platform: tiki
region: VN
language: vi
---

# Chính sách bảo mật thanh toán Tiki

## Cơ chế bảo mật

Hệ thống thanh toán thẻ do các đối tác cổng thanh toán được cấp phép tại Việt Nam cung cấp. Các biện pháp được nêu gồm bảo vệ giao dịch bằng SSL, tiêu chuẩn PCI DSS, xác thực bằng mật khẩu dùng một lần OTP gửi qua SMS, mã hóa MD5 128 bit.

Tiki chỉ lưu chuỗi token đã được đối tác cổng thanh toán mã hóa và không trực tiếp lưu thông tin thẻ của Khách hàng. Thông tin thẻ quốc tế có khả năng xác lập giao dịch không được lưu trên hệ thống Tiki. Với thẻ nội địa, Tiki chỉ lưu mã đơn hàng, mã giao dịch và tên ngân hàng.
