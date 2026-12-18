#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="058"
SKILL_SLUG="hr-overtime-nightshift-calculator"
REPO_URL="https://github.com/vbc-official/hr-overtime-nightshift-calculator.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Tiền lương giờ thực trả" "Tiền lương theo công việc/chức danh thực trả của tháng hiện hành chia cho số giờ làm việc bình thường trong tháng."
  printf '  - %s: %s\n' "Chi tiết log giờ làm việc" "Số giờ OT ban ngày, số giờ làm ca đêm bình thường, số giờ OT ban đêm (từ 22h00 đến 06h00)."
  printf '  - %s: %s\n' "Phân loại ngày phát sinh OT" "Ngày làm việc bình thường, ngày nghỉ hàng tuần, ngày nghỉ lễ/tết/nghỉ có hưởng lương."
  printf '  - %s: %s\n' "Lũy kế giờ OT trong tháng/năm" "Tổng số giờ OT đã thực hiện từ đầu tháng và đầu năm để kiểm tra ngưỡng 40h/tháng và 200h (hoặc 300h)/năm."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Bảng tính chi tiết tiền lương OT và làm việc ban đêm theo từng khung giờ, từng loại ngày."
  printf '%s\n' "2. [ ] Bảng tách phần tiền lương OT chịu thuế TNCN (100%) và phần miễn thuế TNCN (phần vượt 100%)."
  printf '%s\n' "3. [ ] Báo cáo cảnh báo lũy kế giờ OT tháng/năm so với trần 40h/200h/300h."
  printf '%s\n' "4. [ ] Bộ chứng từ lưu trữ hợp lệ thuế: Phiếu đăng ký/xác nhận OT, bảng chấm công và bảng tính lương."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
