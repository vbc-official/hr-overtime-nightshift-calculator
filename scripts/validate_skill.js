#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
  "id": "058",
  "slug": "hr-overtime-nightshift-calculator",
  "title": "Tính lương làm thêm giờ (150%, 200%, 300%) và làm việc ban đêm",
  "description": "Tính toán chính xác tiền lương làm thêm giờ (OT), làm việc ban đêm, làm thêm giờ ban đêm vào ngày thường, ngày nghỉ hàng tuần, ngày lễ Tết và kiểm soát trần giờ OT theo BLLĐ 2019.",
  "category": "Nhân sự, Lao động, Lương & BHXH 2026",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Tiền lương giờ thực trả",
      "detail": "Tiền lương theo công việc/chức danh thực trả của tháng hiện hành chia cho số giờ làm việc bình thường trong tháng."
    },
    {
      "field": "Chi tiết log giờ làm việc",
      "detail": "Số giờ OT ban ngày, số giờ làm ca đêm bình thường, số giờ OT ban đêm (từ 22h00 đến 06h00)."
    },
    {
      "field": "Phân loại ngày phát sinh OT",
      "detail": "Ngày làm việc bình thường, ngày nghỉ hàng tuần, ngày nghỉ lễ/tết/nghỉ có hưởng lương."
    },
    {
      "field": "Lũy kế giờ OT trong tháng/năm",
      "detail": "Tổng số giờ OT đã thực hiện từ đầu tháng và đầu năm để kiểm tra ngưỡng 40h/tháng và 200h (hoặc 300h)/năm."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Xác định tiền lương giờ thực trả làm căn cứ tính OT",
      "actions": [
        "Lấy tiền lương thực trả của công việc đang làm trong tháng (không bao gồm tiền lương OT, làm đêm, phụ cấp không mang tính chất lương).",
        "Chia cho tổng số giờ làm việc bình thường trong tháng thực tế (hoặc số ngày làm việc bình thường trong tháng x số giờ làm việc bình thường trong ngày)."
      ]
    },
    {
      "stepTitle": "Phân loại từng khung giờ theo ngày và thời điểm",
      "actions": [
        "Tách riêng khung giờ ban ngày (06h00 - 22h00) và khung giờ ban đêm (22h00 - 06h00 sáng hôm sau).",
        "Xác định loại ngày tương ứng: Ngày thường (150%), Ngày nghỉ hàng tuần (200%), Ngày Lễ/Tết/Nghỉ hưởng lương (300% chưa kể tiền lương ngày lễ)."
      ]
    },
    {
      "stepTitle": "Áp dụng công thức tính lương OT và phụ cấp làm đêm",
      "actions": [
        "Làm việc ban đêm trong giờ bình thường: cộng thêm ít nhất 30% đơn giá giờ bình thường (= 130%).",
        "Làm thêm giờ vào ban đêm: ngoài hệ số OT (150%/200%/300%) và +30% làm đêm, được trả thêm 20% tiền lương tính theo đơn giá tiền lương hoặc tiền lương thực trả theo công việc làm vào ban ngày của ngày tương ứng (tổng cộng 200% ngày thường, 270% ngày nghỉ tuần, 390% ngày lễ)."
      ]
    },
    {
      "stepTitle": "Kiểm soát trần giờ làm thêm và sự đồng ý của NLĐ",
      "actions": [
        "Kiểm tra tổng số giờ OT ngày <= 50% số giờ làm việc bình thường/ngày (tổng giờ làm + OT <= 12 giờ/ngày).",
        "Kiểm tra trần <= 40 giờ/tháng và <= 200 giờ/năm (hoặc 300 giờ/năm nếu thuộc ngành nghề đặc biệt và có thông báo Sở Lao động)."
      ]
    },
    {
      "stepTitle": "Tách phần miễn thuế TNCN trên bảng lương",
      "actions": [
        "Tính phần chênh lệch được trả cao hơn so với giờ làm việc bình thường (ví dụ: 50% của mức 150%, 100% của mức 200%, 200% của mức 300%).",
        "Ghi nhận phần chênh lệch này vào mục 'Thu nhập miễn thuế TNCN' kèm bảng kê chi tiết giờ OT có xác nhận."
      ]
    }
  ],
  "rules": [
    "OT ban ngày: Ngày thường >= 150%; Ngày nghỉ tuần >= 200%; Ngày Lễ/Tết >= 300% (chưa kể lương ngày lễ đối với NLĐ hưởng lương tháng).",
    "Làm đêm bình thường: >= 130% (100% + 30%).",
    "OT ban đêm = Hệ số OT (150%/200%/300%) + 30% (làm đêm) + 20% x (Đơn giá ngày tương ứng: 100% ngày thường, 200% ngày nghỉ tuần, 300% ngày lễ) -> Ngày thường: 200% (nếu trước đó đã làm ban ngày) hoặc 210% tùy cách tính cụ thể theo Điều 57 NĐ 145/2020; Ngày nghỉ tuần: 270%; Ngày lễ: 390%.",
    "Phần miễn thuế TNCN = Tiền lương OT thực nhận - (Số giờ OT x Đơn giá giờ làm việc bình thường)."
  ],
  "pitfalls": [
    "Quên cộng thêm 20% của đơn giá ban ngày của ngày tương ứng khi tính OT vào ban đêm (chỉ tính 150% + 30% = 180% thay vì 200%/210%).",
    "Gộp toàn bộ tiền OT vào thu nhập chịu thuế TNCN mà không tách phần chênh lệch được miễn thuế.",
    "Cho nhân sự OT vượt 40 giờ/tháng hoặc không có Phiếu xác nhận đồng ý làm thêm giờ của NLĐ."
  ],
  "checklist": [
    "Bảng tính chi tiết tiền lương OT và làm việc ban đêm theo từng khung giờ, từng loại ngày.",
    "Bảng tách phần tiền lương OT chịu thuế TNCN (100%) và phần miễn thuế TNCN (phần vượt 100%).",
    "Báo cáo cảnh báo lũy kế giờ OT tháng/năm so với trần 40h/200h/300h.",
    "Bộ chứng từ lưu trữ hợp lệ thuế: Phiếu đăng ký/xác nhận OT, bảng chấm công và bảng tính lương."
  ]
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
