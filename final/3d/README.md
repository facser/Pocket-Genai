# 圖生 3D：艾登、哥布林與武器

把角色設定圖變成遊戲裡會動的 3D 角色。網頁上的說明在第 12 週頁面「五、圖生 3D」；這裡是重現用的步驟。

```
A 字站姿圖（Krea 2）→ Hunyuan3D-2.1 白模＋PBR 貼圖 → 焊接頂點、換公分 → Mixamo 綁骨＋動作
→ fbx2glb.mjs 合成一個 .glb → glbtex.py 塞回貼圖 → headfix.py／glbshrink.py 修整 → final/play/models/
```

## 檔案

| 檔案 | 用途 |
|---|---|
| [`prompts_3d.md`](prompts_3d.md) | 五張輸入圖的完整提示詞（艾登、哥布林的 A 字站姿，長劍、圓盾、彎刀） |
| `prompts_3d.py` | 產生 `prompts_3d.md` 與 `apose_workflow.json` |
| `apose_workflow.json` | ComfyUI 工作流：第 12 週 B 組人物誌工作流改成 denoise 1.0（不參考底圖），預設提示詞是艾登 |
| `setup_hy3d.sh` | 在實驗室主機安裝 Hunyuan3D-2.1（獨立的 Python 3.10 環境，不碰 ComfyUI 的 Python），並產生 `run_3d.sh` |
| `make_3d.py` | 圖 → 白模 → 上貼圖。形狀和貼圖拆成兩個程序跑，24 GB 顯存才放得下 |
| `fbx2glb.mjs` | 把 Mixamo 下載的多個 FBX（一個帶皮膚、其餘各一個動作）合成一個 `.glb` |
| `glbtex.py` | 把底色、金屬度、粗糙度貼圖塞回 `.glb` 的材質 |
| `headfix.py` | 哥布林頭頂被貼成灰藍色：只在頭部範圍內，把偏藍、偏灰的像素換成臉上的綠色皮膚 |
| `glbshrink.py` | 把 `.glb` 裡的貼圖縮到指定邊長（武器用 1024） |

## 步驟

### 1. 輸入圖（ComfyUI，Krea 2）

1. `python final/3d/prompts_3d.py`（在倉庫根目錄；讀 `weeks/w12/workflow/b_portrait_workflow.json` 當範本）。
2. 把 `apose_workflow.json` 拖進 ComfyUI，從 `prompts_3d.md` 貼上提示詞出圖。模型、LoRA 與採樣設定見 [`weeks/w12/README.md`](../../weeks/w12/README.md)。
3. 挑好的一採圖存成 `ComfyUI/input/d20_3d/<key>.png`，key 是 `aiden-apose`、`goblin-apose`、`aiden-sword`、`aiden-shield`、`goblin-scimitar`。

輸入圖刻意畫成「方便建模」的樣子：正面、全身、雙手張開成 A 字、灰色背景、沒有透視、手上什麼都不拿。武器分開生成，之後再掛到手上。

### 2. Hunyuan3D-2.1（實驗室 RTX 4090）

```bash
bash d20_3d/kit/setup_hy3d.sh          # 在 ComfyUI 資料夾執行，只要一次（約 20～40 分鐘）
bash d20_3d/run_3d.sh aiden-apose      # 先試一個
bash d20_3d/run_3d.sh                  # input/d20_3d/ 裡全部
bash d20_3d/run_3d.sh aiden-apose --stage paint   # 只重跑貼圖
```

每張圖輸出 `<key>_white.glb`（白模）、`<key>_textured.glb`（帶貼圖，帶回這個）與 `run_<stage>.json`（參數與耗時）。
白模太粗可加 `--octree 512`；背面貼圖糊可加 `--views 9 --res 768`。

### 3. Mixamo 綁骨與動作

1. 上傳前先焊接貼圖接縫拆開的頂點（艾登 30637 → 19894 個），把單位換成公分、腳底對齊原點，否則 Mixamo 綁骨失敗或衣服沿接縫裂開。這一步是一次性的處理，腳本沒有留在倉庫裡。
2. 在 Mixamo 上傳、放關節標記；骨架選 **No Fingers**（25 根骨頭）。
3. 挑動作，每個動作下載一個 FBX：
   - 艾登（劍盾系列）：idle、run、attack、hit、death、block
   - 哥布林：idle、run、attack、hit、death

### 4. 合成 .glb

```bash
npm i three@0.128.0     # 並把 node_modules/three/package.json 加上 "type":"module"、main 改成 build/three.module.js
node fbx2glb.mjs aiden_raw.glb aiden-apose.fbx aiden_idle.fbx=idle aiden_run.fbx=run aiden_attack.fbx=attack! \
     aiden_hit.fbx=hit aiden_death.fbx=death "Body Block.fbx"=block
python glbtex.py aiden_raw.glb aiden.glb 底色.jpg 金屬度.jpg 粗糙度.jpg
```

- 動作名稱後面加 `!` 代表原地播放：只去掉臀部的水平位移，身體扭轉保留（艾登的攻擊原本會往前衝 2.3 公尺）。
- `fbx2glb.mjs` 會焊接頂點、翻轉 UV 的 V 軸（FBX 和 glTF 上下相反），並把公分縮回公尺。
- 哥布林多一步：`python headfix.py goblin.obj goblin_tex.jpg goblin_tex_fixed.jpg`，再用修好的貼圖跑 `glbtex.py`。
- 武器沒有骨架，直接 `python glbshrink.py sword_textured.glb sword.glb 1024`。

### 5. 放進遊戲

把 `aiden.glb`、`goblin.glb`、`sword.glb`、`shield.glb`、`scimitar.glb` 放進 [`final/play/models/`](../play/models/README.md)，再執行 `python src/build.py` 產生直接開檔（file://）用的 `.glb.js`。
武器的掛點（掛在哪根骨頭、位移、旋轉）在 `final/play/index.html` 的 `PROP_ATTACH`，依角色分開設定。任何模型載入失敗，遊戲都會退回內建的程式模型。

## 授權

- Hunyuan3D-2.1：Tencent Hunyuan 3D 2.1 Community License（授權地區不含歐盟、英國、南韓），只在實驗室主機上執行。
- Mixamo：Adobe 帳號免費使用；角色與動作可用在個人與商業專案，但不能單獨轉散布原始動作檔，所以倉庫只放合成後的 `.glb`。
- Three.js：MIT。本資料夾的腳本是本作品集自寫的。
