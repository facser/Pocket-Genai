#!/usr/bin/env bash
# 在 4090 主機上安裝 Hunyuan3D-2.1（形狀＋PBR 貼圖），全部放在 ComfyUI 資料夾裡，但用獨立的 Python 3.10 環境，
# 不碰 ComfyUI 自己的 Python。可以重跑：做過的步驟會跳過。
# 用法：在 ComfyUI 資料夾執行  bash d20_3d/kit/setup_hy3d.sh      （或 bash setup_hy3d.sh <ComfyUI 資料夾>）
#   ComfyUI/d20_3d/            程式碼（Hunyuan3D-2.1）、venv、run_3d.sh
#   ComfyUI/models/hunyuan3d/  模型權重（Hugging Face 快取）
#   ComfyUI/input/d20_3d/      輸入圖 <key>.png
#   ComfyUI/output/d20_3d/3d/  輸出的 3D 模型
set -euo pipefail
say() { printf '\n== %s\n' "$*"; }
die() { printf '\n!! %s\n' "$*" >&2; exit 1; }
COMFY="$(cd "${1:-$PWD}" && pwd)"
[ -f "$COMFY/main.py" ] && [ -d "$COMFY/models" ] || die "$COMFY 不像 ComfyUI 資料夾（找不到 main.py、models/）。請在 ComfyUI 資料夾執行，或把路徑當參數"
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$COMFY/d20_3d"
REPO="$ROOT/Hunyuan3D-2.1"
VENV="$ROOT/venv"
export HF_HOME="$COMFY/models/hunyuan3d"
mkdir -p "$ROOT" "$HF_HOME" "$COMFY/input/d20_3d" "$COMFY/output/d20_3d/3d"
echo "ComfyUI：$COMFY"

say "1/7 檢查環境"
command -v nvidia-smi >/dev/null || die "找不到 nvidia-smi"
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv,noheader
VRAM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
[ "$VRAM" -ge 22000 ] || die "顯存 ${VRAM} MiB，貼圖需要約 21 GB"
FREE_GB=$(df -Pk "$COMFY" | awk 'NR==2{print int($4/1048576)}')
echo "可用空間 ${FREE_GB} GB（需要約 40 GB：套件 ~12、模型 ~15、暫存）"
[ "$FREE_GB" -ge 35 ] || die "空間不足"
if command -v nvcc >/dev/null; then nvcc --version | tail -1
elif [ -x /usr/local/cuda/bin/nvcc ]; then export PATH=/usr/local/cuda/bin:$PATH; nvcc --version | tail -1
else die "找不到 nvcc（CUDA Toolkit）。貼圖模組要編譯，請先裝 CUDA 12.x Toolkit，或把它的 bin 加進 PATH 後重跑"; fi
command -v g++ >/dev/null || die "找不到 g++（編譯貼圖模組要用）"
command -v git >/dev/null || die "找不到 git"

say "2/7 建立 Python 3.10 環境（requirements 鎖定的 numpy 1.24、pymeshlab 2022、bpy 4.0 都只支援到 3.10）"
if [ ! -x "$VENV/bin/python" ]; then
  if command -v uv >/dev/null; then uv venv -p 3.10 "$VENV"
  elif command -v python3.10 >/dev/null; then python3.10 -m venv "$VENV"
  elif command -v conda >/dev/null; then conda create -y -p "$VENV" python=3.10
  else die "沒有 python3.10、uv 或 conda。可以先：curl -LsSf https://astral.sh/uv/install.sh | sh"; fi
fi
PY="$VENV/bin/python"
"$PY" -V
"$PY" -c 'import sys; sys.exit(sys.version_info[:2] != (3, 10))' || \
  die "$VENV 不是 Python 3.10。刪掉它再重跑：rm -rf \"$VENV\""
if [ ! -x "$VENV/bin/pip" ] || ! "$PY" -m pip -V >/dev/null 2>&1; then "$PY" -m ensurepip --upgrade; fi
PIP="$PY -m pip"
$PIP install -q --upgrade pip wheel setuptools

say "3/7 下載 Hunyuan3D-2.1 程式碼"
[ -d "$REPO/.git" ] || git clone --depth 1 https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1 "$REPO"
git -C "$REPO" log -1 --format='commit %h %cd'

say "4/7 安裝 PyTorch 2.5.1（cu124）與套件"
$PIP install torch==2.5.1 torchvision==0.20.1 torchaudio==2.5.1 --index-url https://download.pytorch.org/whl/cu124
# bpy（Blender，只用來把 OBJ 轉成 GLB）和 deepspeed（訓練用）常裝不起來，先拿掉，最後再試著裝；
# 沒有 bpy 時 make_3d.py 會改用 trimesh 轉 GLB。
grep -viE '^(bpy|deepspeed)([=<> ]|$)' "$REPO/requirements.txt" > "$ROOT/requirements_d20.txt"
$PIP install -r "$ROOT/requirements_d20.txt"
$PIP install "setuptools<81"   # pytorch_lightning 需要 pkg_resources
$PIP install bpy==4.0.0 --extra-index-url https://pypi.org/simple || echo "!! bpy 沒裝上（不影響）：make_3d.py 會改用 trimesh 轉 GLB"
"$PY" -c "import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available())"

say "5/7 編譯 custom_rasterizer"
( cd "$REPO/hy3dpaint/custom_rasterizer" && $PIP install --no-build-isolation -e . )

say "6/7 編譯 DifferentiableRenderer"
( cd "$REPO/hy3dpaint/DifferentiableRenderer" && PATH="$VENV/bin:$PATH" bash compile_mesh_painter.sh )

say "7/7 RealESRGAN 權重與 make_3d.py"
mkdir -p "$REPO/hy3dpaint/ckpt"
[ -s "$REPO/hy3dpaint/ckpt/RealESRGAN_x4plus.pth" ] || \
  wget -q --show-progress https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth -P "$REPO/hy3dpaint/ckpt"
cp "$HERE/make_3d.py" "$REPO/make_3d.py"
cat > "$ROOT/run_3d.sh" <<EOF
#!/usr/bin/env bash
# 用法：bash d20_3d/run_3d.sh                 → input/d20_3d/ 裡所有 png
#       bash d20_3d/run_3d.sh aiden-apose     → 只跑這幾個 key（key 後面可接 --stage paint、--octree 512 等參數）
set -euo pipefail
export HF_HOME="$HF_HOME"
IN="$COMFY/input/d20_3d"; OUT="$COMFY/output/d20_3d/3d"
imgs=(); extra=(); opt=0
for a in "\$@"; do case "\$a" in -*) opt=1;; esac; if [ \$opt = 1 ]; then extra+=("\$a"); else imgs+=("\$IN/\$a.png"); fi; done
[ \${#imgs[@]} -gt 0 ] || imgs=("\$IN"/*.png)
"$PY" "$REPO/make_3d.py" "\${imgs[@]}" --out "\$OUT" \${extra[@]+"\${extra[@]}"} 2>&1 | tee -a "$ROOT/run.log"
EOF
chmod +x "$ROOT/run_3d.sh"

cat <<EOF

安裝完成。之後每次使用（在 ComfyUI 資料夾）：
  bash d20_3d/run_3d.sh aiden-apose      先試艾登
  bash d20_3d/run_3d.sh                  input/d20_3d/ 裡全部
第一次執行會下載 tencent/Hunyuan3D-2.1 與 facebook/dinov2-giant（約十多 GB）到 models/hunyuan3d/。
EOF
