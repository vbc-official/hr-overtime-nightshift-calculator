#!/usr/bin/env python3
"""Python runner and input validator for hr-overtime-nightshift-calculator."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
