#!/usr/bin/env bash
# 依序執行三個檢查節點；任何一個失敗就停下（對應 graph 中的「退回」箭頭）
set -e
cd "$(dirname "$0")/.."
R=${1:-run-log/final-checks.md}
echo "# 檢查報告 $(date '+%Y-%m-%d %H:%M')" > "$R"; echo >> "$R"
python3 tools/lint_wiki.py   --report "$R"   # N6：失敗 → 退回 N5 修 wiki
python3 tools/check_slides.py --report "$R"  # N10：失敗 → 退回 N9／N7／N5
python3 tools/render_check.py --report "$R"  # N11：失敗 → 退回 N9 排版
echo "✅ 全部通過" | tee -a "$R"
