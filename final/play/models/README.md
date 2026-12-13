# 3D 模型資料夾

| 檔名 | 用途 | 來源 |
|---|---|---|
| `aiden.glb` | 主角艾登，帶 25 根骨頭與 idle／run／attack／hit／death／block 六個動作 | Hunyuan3D-2.1 生成 → Mixamo 綁骨與動作 → `final/3d/fbx2glb.mjs` 轉檔 |
| `goblin.glb` | 哥布林（克拉格莫伏兵），帶 idle／run／attack／hit／death；頭頂原圖看不到的部分已補成綠色皮膚 | 同上，`headfix` 修貼圖 |
| `scimitar.glb` | 哥布林彎刀，掛到右手 | Hunyuan3D-2.1 生成 |
| `sword.glb`、`shield.glb` | 艾登的長劍與圓盾，執行時掛到右手與左前臂（掛點見 `index.html` 的 `PROP_ATTACH`） | Hunyuan3D-2.1 生成，貼圖縮到 1024 |
| `*.glb.js` | 上面檔案的 base64 版本，直接開檔（file://）時用 | `src/build.py` 的 `DATA_JS` 自動產生，不要手改 |

另外有三個選用的模型位置，預設留空，直接用程式內建的模型：內建騎士（艾登載入失敗時的備援；首領「亡骸騎士」用它的壓暗版本）、哥布林（無骨架版）、營火堆。
要換成自己的模型，把 `.glb` 放進這個資料夾，再到 `../config.js` 填 `MODEL_PLAYER`、`MODEL_GOBLIN`、`MODEL_CAMPFIRE`（或在遊戲「⚙️ 設定 → 開發者」填網址）。

更新 `aiden.glb` 等檔案後，要重新執行 `python src/build.py` 讓 `.glb.js` 同步。
