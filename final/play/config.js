/*
 * Pocket DM 前端設定（GitHub Pages 用）
 *
 * API_BASE：AI 後端（FastAPI）的網址。
 *   - 留空：GitHub Pages 上會直接使用「瀏覽器內建模擬 Agent」，不需要後端也能完整遊玩。
 *   - 填入網址：例如 Colab 透過 cloudflared / ngrok 產生的 https 網址：
 *       API_BASE: 'https://xxxx-xx-xx.trycloudflare.com'
 *   注意：GitHub Pages 是 https，後端也必須是 https，否則瀏覽器會封鎖（Mixed Content）。
 *   遊戲內「⚙️ 設定」填的網址會存在瀏覽器 localStorage，優先於這裡的設定。
 */
window.POCKET_DM_CONFIG = {
  API_BASE: '',
  // 選用的 .glb 模型路徑（相對於 index.html）；留空就直接用程式內建的模型，不會去要檔案
  MODEL_PLAYER: '',     // 內建騎士（艾登載入失敗時的備援；首領亡骸騎士用它的壓暗版本）
  MODEL_GOBLIN: '',     // 哥布林（無骨架版）
  MODEL_CAMPFIRE: '',   // 營火堆
  // 主角艾登：Hunyuan3D-2.1 生成 → Mixamo 綁骨 → fbx2glb.mjs 轉檔，內含 idle/run/attack/hit/death/block 六個動作
  MODEL_AIDEN: './models/aiden.glb',
  PROP_SWORD: './models/sword.glb',
  PROP_SHIELD: './models/shield.glb',
  // 哥布林（骨架版）：idle/run/attack/hit/death；載入失敗時退回內建哥布林
  MODEL_GOBLIN_RIG: './models/goblin.glb',
  PROP_SCIMITAR: './models/scimitar.glb'
};
