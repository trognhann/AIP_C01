#!/usr/bin/env bash
# Thiết lập một máy mới để học AIP-C01 (macOS / Linux / WSL / Git Bash):
#   1. Kiểm tra Python ≥ 3.10   2. Tạo .venv + cài thư viện cho lab
#   3. Tải tài liệu khoá học vào materials/   4. Kiểm tra AWS CLI & credentials
# Chạy từ gốc repo:  bash scripts/setup.sh      (chạy lại nhiều lần cũng không sao)
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-python3}"
step() { printf "\n\033[1m== %s\033[0m\n" "$1"; }

step "1. Python"
"$PY" -c 'import sys; v=sys.version_info; sys.exit(0) if v >= (3, 10) else sys.exit(f"❌ Cần Python ≥ 3.10, máy đang có {sys.version.split()[0]}")'
echo "✓ $("$PY" --version)"

step "2. Môi trường ảo .venv + thư viện lab"
[ -d .venv ] || "$PY" -m venv .venv
if [ -x .venv/bin/python ]; then VPY=.venv/bin/python; else VPY=.venv/Scripts/python; fi  # Git Bash trên Windows
"$VPY" -m pip install -q --upgrade pip
"$VPY" -m pip install -q -r labs/requirements.txt
echo "✓ Đã cài labs/requirements.txt vào .venv"

step "3. Tài liệu khoá học"
"$VPY" scripts/download_materials.py || echo "⚠️  Bỏ qua bước tải tài liệu — chạy lại sau: python3 scripts/download_materials.py"

step "4. AWS CLI"
if command -v aws >/dev/null 2>&1; then
  echo "✓ $(aws --version 2>&1)"
  if ACCOUNT=$(aws sts get-caller-identity --query Account --output text 2>/dev/null); then
    echo "✓ Credentials OK — tài khoản $ACCOUNT, Region $(aws configure get region || echo '(chưa đặt)')"
  else
    echo "⚠️  Chưa có credentials: chạy 'aws configure' (IAM user) hoặc 'aws sso login' (IAM Identity Center)."
  fi
else
  echo "⚠️  Chưa cài AWS CLI: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
fi

step "Xong"
"$VPY" .claude/skills/aip-c01-coach/scripts/progress.py | head -3
cat <<'EOF'

Tiếp theo:
  source .venv/bin/activate          # Windows: .venv\Scripts\activate
  python labs/00-setup-converse/check_setup.py
  claude                             # mở Claude Code rồi hỏi "hôm nay học gì?"
Đầu buổi: git pull · Cuối buổi: commit + push PROGRESS.md và notes/ để máy kia có tiến độ mới.
EOF
