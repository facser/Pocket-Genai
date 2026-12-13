// Pocket DM 法典 — 共用互動：放大檢視、複製按鈕、點擊才載入的 iframe、進場動畫
(() => {
  // 放大檢視
  const dlg = document.createElement('dialog');
  dlg.className = 'lb';
  dlg.innerHTML = '<button class="x" aria-label="關閉">×</button><div class="lbw"><figure style="margin:0"><img alt=""><p class="lbc"></p></figure></div>';
  document.body.appendChild(dlg);
  const img = dlg.querySelector('img'), cap = dlg.querySelector('.lbc');
  document.addEventListener('click', e => {
    const a = e.target.closest('a.zoom');
    if (!a) return;
    e.preventDefault();
    img.src = a.href;
    img.alt = a.querySelector('img')?.alt || '';
    cap.textContent = a.dataset.cap || '';
    dlg.showModal();
  });
  dlg.addEventListener('click', e => { if (e.target === dlg || e.target.closest('.x') || e.target.closest('.lbw')) dlg.close(); });

  // 程式碼複製
  document.querySelectorAll('.code-box').forEach(box => {
    const b = document.createElement('button');
    b.className = 'copy'; b.type = 'button'; b.textContent = '複製';
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(box.querySelector('pre').innerText); b.textContent = '已複製'; }
      catch { b.textContent = '請手動選取'; }
      setTimeout(() => (b.textContent = '複製'), 1600);
    });
    box.appendChild(b);
  });

  // 點擊後才載入 iframe（3D 遊戲、簡報等重的內容）
  document.querySelectorAll('button.play[data-src]').forEach(btn => {
    btn.addEventListener('click', () => {
      const f = document.createElement('iframe');
      f.src = btn.dataset.src;
      f.title = btn.dataset.title || '互動展示';
      f.allow = 'fullscreen; autoplay';
      f.allowFullscreen = true;
      btn.replaceWith(f);
    });
  });

  // 進場動畫
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(en => { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }), { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.rv').forEach(el => io.observe(el));
  } else document.querySelectorAll('.rv').forEach(el => el.classList.add('in'));
})();
