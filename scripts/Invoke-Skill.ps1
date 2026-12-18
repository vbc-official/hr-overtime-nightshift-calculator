<#
.SYNOPSIS
PowerShell runner for standalone skill repository hr-overtime-nightshift-calculator.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/hr-overtime-nightshift-calculator'
)

$ErrorActionPreference = 'Stop'
$SkillId = '058'
$SkillSlug = 'hr-overtime-nightshift-calculator'
$RepoUrl = 'https://github.com/vbc-official/hr-overtime-nightshift-calculator.git'

$RequiredInputs = @(
    @{ Field = 'Tiền lương giờ thực trả'; Detail = 'Tiền lương theo công việc/chức danh thực trả của tháng hiện hành chia cho số giờ làm việc bình thường trong tháng.' },
    @{ Field = 'Chi tiết log giờ làm việc'; Detail = 'Số giờ OT ban ngày, số giờ làm ca đêm bình thường, số giờ OT ban đêm (từ 22h00 đến 06h00).' },
    @{ Field = 'Phân loại ngày phát sinh OT'; Detail = 'Ngày làm việc bình thường, ngày nghỉ hàng tuần, ngày nghỉ lễ/tết/nghỉ có hưởng lương.' },
    @{ Field = 'Lũy kế giờ OT trong tháng/năm'; Detail = 'Tổng số giờ OT đã thực hiện từ đầu tháng và đầu năm để kiểm tra ngưỡng 40h/tháng và 200h (hoặc 300h)/năm.' }
)
$Checklist = @(
    'Bảng tính chi tiết tiền lương OT và làm việc ban đêm theo từng khung giờ, từng loại ngày.',
    'Bảng tách phần tiền lương OT chịu thuế TNCN (100%) và phần miễn thuế TNCN (phần vượt 100%).',
    'Báo cáo cảnh báo lũy kế giờ OT tháng/năm so với trần 40h/200h/300h.',
    'Bộ chứng từ lưu trữ hợp lệ thuế: Phiếu đăng ký/xác nhận OT, bảng chấm công và bảng tính lương.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Tính lương làm thêm giờ (150%, 200%, 300%) và làm việc ban đêm'
            Category = 'Nhân sự, Lao động, Lương & BHXH 2026'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
