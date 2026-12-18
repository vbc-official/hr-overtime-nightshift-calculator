# Tính lương làm thêm giờ (150%, 200%, 300%) và làm việc ban đêm

> **Nhóm chuyên môn:** Nhân sự, Lao động, Lương & BHXH 2026 | **Kho độc lập:** `vbc-official/hr-overtime-nightshift-calculator` | **Giấy phép:** MIT

Tính toán chính xác tiền lương làm thêm giờ (OT), làm việc ban đêm, làm thêm giờ ban đêm vào ngày thường, ngày nghỉ hàng tuần, ngày lễ Tết và kiểm soát trần giờ OT theo BLLĐ 2019.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Tính lương làm thêm giờ (150%, 200%, 300%) và làm việc ban đêm** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Khi tính bảng lương hàng tháng cho bộ phận có phát sinh tăng ca (OT) hoặc làm việc ca đêm (22h00 đến 06h00 sáng hôm sau).
- Khi lập kế hoạch huy động nhân sự làm thêm giờ dịp cao điểm để không vượt quá giới hạn trần 40 giờ/tháng và 200-300 giờ/năm.
- Khi kiểm toán bảng lương để xác định phần thu nhập tăng ca được miễn thuế TNCN.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `hr-overtime-nightshift-calculator` để thực hiện: Tính lương làm thêm giờ (150%, 200%, 300%) và làm việc ban đêm."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Tính lương làm thêm giờ (150%, 200%, 300%) và làm việc ban đêm."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Tính lương làm thêm giờ (150%, 200%, 300%) và làm việc ban đêm."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Bộ luật Lao động 2019 (Điều 98 về tiền lương làm thêm giờ, làm việc vào ban đêm; Điều 105, 106, 107 về thời giờ làm việc và giới hạn làm thêm giờ).
- Nghị định 145/2020/NĐ-CP (Điều 55, 56, 57, 58 hướng dẫn công thức tính tiền lương làm thêm giờ và làm việc ban đêm).
- Thông tư 111/2013/TT-BTC (miễn thuế TNCN đối với phần tiền lương làm việc ban đêm, làm thêm giờ được trả cao hơn).

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Tiền lương giờ thực trả** | Tiền lương theo công việc/chức danh thực trả của tháng hiện hành chia cho số giờ làm việc bình thường trong tháng. |
| **Chi tiết log giờ làm việc** | Số giờ OT ban ngày, số giờ làm ca đêm bình thường, số giờ OT ban đêm (từ 22h00 đến 06h00). |
| **Phân loại ngày phát sinh OT** | Ngày làm việc bình thường, ngày nghỉ hàng tuần, ngày nghỉ lễ/tết/nghỉ có hưởng lương. |
| **Lũy kế giờ OT trong tháng/năm** | Tổng số giờ OT đã thực hiện từ đầu tháng và đầu năm để kiểm tra ngưỡng 40h/tháng và 200h (hoặc 300h)/năm. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Tiền lương giờ thực trả": "<Tiền lương theo công việc/chức danh thực trả của>",
  "Chi tiết log giờ làm việc": "<Số giờ OT ban ngày, số giờ làm ca đêm bình thườn>",
  "Phân loại ngày phát sinh OT": "<Ngày làm việc bình thường, ngày nghỉ hàng tuần, >",
  "Lũy kế giờ OT trong tháng/năm": "<Tổng số giờ OT đã thực hiện từ đầu tháng và đầu >"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Xác định tiền lương giờ thực trả làm căn cứ tính OT
  - Lấy tiền lương thực trả của công việc đang làm trong tháng (không bao gồm tiền lương OT, làm đêm, phụ cấp không mang tính chất lương).
  - Chia cho tổng số giờ làm việc bình thường trong tháng thực tế (hoặc số ngày làm việc bình thường trong tháng x số giờ làm việc bình thường trong ngày).

### Bước 2: Phân loại từng khung giờ theo ngày và thời điểm
  - Tách riêng khung giờ ban ngày (06h00 - 22h00) và khung giờ ban đêm (22h00 - 06h00 sáng hôm sau).
  - Xác định loại ngày tương ứng: Ngày thường (150%), Ngày nghỉ hàng tuần (200%), Ngày Lễ/Tết/Nghỉ hưởng lương (300% chưa kể tiền lương ngày lễ).

### Bước 3: Áp dụng công thức tính lương OT và phụ cấp làm đêm
  - Làm việc ban đêm trong giờ bình thường: cộng thêm ít nhất 30% đơn giá giờ bình thường (= 130%).
  - Làm thêm giờ vào ban đêm: ngoài hệ số OT (150%/200%/300%) và +30% làm đêm, được trả thêm 20% tiền lương tính theo đơn giá tiền lương hoặc tiền lương thực trả theo công việc làm vào ban ngày của ngày tương ứng (tổng cộng 200% ngày thường, 270% ngày nghỉ tuần, 390% ngày lễ).

### Bước 4: Kiểm soát trần giờ làm thêm và sự đồng ý của NLĐ
  - Kiểm tra tổng số giờ OT ngày <= 50% số giờ làm việc bình thường/ngày (tổng giờ làm + OT <= 12 giờ/ngày).
  - Kiểm tra trần <= 40 giờ/tháng và <= 200 giờ/năm (hoặc 300 giờ/năm nếu thuộc ngành nghề đặc biệt và có thông báo Sở Lao động).

### Bước 5: Tách phần miễn thuế TNCN trên bảng lương
  - Tính phần chênh lệch được trả cao hơn so với giờ làm việc bình thường (ví dụ: 50% của mức 150%, 100% của mức 200%, 200% của mức 300%).
  - Ghi nhận phần chênh lệch này vào mục 'Thu nhập miễn thuế TNCN' kèm bảng kê chi tiết giờ OT có xác nhận.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- OT ban ngày: Ngày thường >= 150%; Ngày nghỉ tuần >= 200%; Ngày Lễ/Tết >= 300% (chưa kể lương ngày lễ đối với NLĐ hưởng lương tháng).
- Làm đêm bình thường: >= 130% (100% + 30%).
- OT ban đêm = Hệ số OT (150%/200%/300%) + 30% (làm đêm) + 20% x (Đơn giá ngày tương ứng: 100% ngày thường, 200% ngày nghỉ tuần, 300% ngày lễ) -> Ngày thường: 200% (nếu trước đó đã làm ban ngày) hoặc 210% tùy cách tính cụ thể theo Điều 57 NĐ 145/2020; Ngày nghỉ tuần: 270%; Ngày lễ: 390%.
- Phần miễn thuế TNCN = Tiền lương OT thực nhận - (Số giờ OT x Đơn giá giờ làm việc bình thường).

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Quên cộng thêm 20% của đơn giá ban ngày của ngày tương ứng khi tính OT vào ban đêm (chỉ tính 150% + 30% = 180% thay vì 200%/210%).
- [!] Gộp toàn bộ tiền OT vào thu nhập chịu thuế TNCN mà không tách phần chênh lệch được miễn thuế.
- [!] Cho nhân sự OT vượt 40 giờ/tháng hoặc không có Phiếu xác nhận đồng ý làm thêm giờ của NLĐ.

### Checklist đầu ra bắt buộc
- [ ] Bảng tính chi tiết tiền lương OT và làm việc ban đêm theo từng khung giờ, từng loại ngày.
- [ ] Bảng tách phần tiền lương OT chịu thuế TNCN (100%) và phần miễn thuế TNCN (phần vượt 100%).
- [ ] Báo cáo cảnh báo lũy kế giờ OT tháng/năm so với trần 40h/200h/300h.
- [ ] Bộ chứng từ lưu trữ hợp lệ thuế: Phiếu đăng ký/xác nhận OT, bảng chấm công và bảng tính lương.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/hr-overtime-nightshift-calculator.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\hr-overtime-nightshift-calculator` (Windows) hoặc `~/.gemini/config/plugins/hr-overtime-nightshift-calculator` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/hr-overtime-nightshift-calculator/` vào `.agents/skills/hr-overtime-nightshift-calculator` hoặc `.claude/skills/hr-overtime-nightshift-calculator`.

### Cấu trúc tệp trong Repository
```text
hr-overtime-nightshift-calculator/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/hr-overtime-nightshift-calculator/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
