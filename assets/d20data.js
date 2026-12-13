// 讀取網站內的資料檔（JSON／二進位）。直接從資料夾開網頁（file://）時瀏覽器不准 fetch 本機檔案，
// 所以建置時每個資料檔旁邊都有一份 <檔名>.js（見 src/build.py 的 DATA_JS），這裡用 <script> 載入它。
window.d20Data = (url, kind = 'json') => new Promise((resolve, reject) => {
  const s = document.createElement('script');
  s.src = url + '.js';
  s.onload = () => {
    const v = (window.D20_DATA || {})[s.src]; s.remove();
    if (v === undefined) return reject(new Error('資料載入失敗：' + url));
    if (kind === 'bin') { const b = atob(v), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); resolve(u.buffer); }
    else resolve(v);
  };
  s.onerror = () => reject(new Error('資料載入失敗：' + url));
  document.head.appendChild(s);
});
