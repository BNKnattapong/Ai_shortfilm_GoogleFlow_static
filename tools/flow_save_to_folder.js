// Google Flow — save every "SHOT NN:" image at full size as sNN.jpg into a folder you pick (Chrome only).
//
// Why: Flow's file links (flow.google.com/asb/...=s0) only open with your Google sign-in, so a cloud machine
// cannot download them, and the Claude desktop app's built-in browser does not save downloads. Chrome's
// File System Access API writes straight into a folder on your computer instead — one folder pick, no clicking
// download 31 times.
//
// Use in Chrome (your own, signed in to Flow), on the project page:
// 1. Paste this file into the console. A red button appears in the middle of the page.
// 2. Click it, pick the parent folder (e.g. Movies/ai), allow "edit files". It creates <folder>/ChiangYan
//    (change SUB below) and writes s01.jpg … sNN.jpg. Watch window.__status.
// 3. Connect that folder to the Claude chat ("Add folder") so the render can pick the files up.
const SUB = 'ChiangYan';

(async () => {
  // Map shot number -> original-size URL (thumbnail URL with the size suffix replaced by =s0).
  const sc = [...document.querySelectorAll('*')]
    .filter(e => e.scrollHeight > e.clientHeight + 200 && getComputedStyle(e).overflowY.match(/auto|scroll/))
    .sort((a, b) => b.scrollHeight - a.scrollHeight)[0];
  const map = {};
  for (let y = 0; y <= (sc ? sc.scrollHeight : 0) + 400; y += 300) {
    if (sc) sc.scrollTop = y;
    await new Promise(r => setTimeout(r, 350));
    document.querySelectorAll('img').forEach(i => {
      if (!i.src.includes('/asb/')) return;
      let p = i;
      for (let d = 0; d < 12 && p; d++) {
        p = p.parentElement; if (!p) break;
        const ms = [...p.innerText.matchAll(/SHOT (\d\d):/g)];
        if (ms.length === 1) { map[+ms[0][1]] = i.src.replace(/=s\d+(-rw)?$/, '') + '=s0'; break; }
        if (ms.length > 1) break;
      }
    });
  }
  if (sc) sc.scrollTop = 0;
  window.__MAP = map;
  console.log('found shots', Object.keys(map).join(','));

  const b = document.createElement('button');
  b.textContent = `Save ${Object.keys(map).length} images`;
  Object.assign(b.style, { position: 'fixed', left: '40%', top: '45%', zIndex: 999999, padding: '24px 32px',
    fontSize: '22px', background: '#c0392b', color: '#fff', borderRadius: '12px', border: '0' });
  window.__status = 'idle';
  b.onclick = async () => {
    try {
      window.__status = 'picking';
      const dir = await window.showDirectoryPicker({ id: 'shortfilm', startIn: 'videos', mode: 'readwrite' });
      const sub = await dir.getDirectoryHandle(SUB, { create: true });
      let n = 0;
      for (const [k, url] of Object.entries(map)) {
        const blob = await (await fetch(url)).blob();
        const fh = await sub.getFileHandle('s' + String(k).padStart(2, '0') + '.jpg', { create: true });
        const w = await fh.createWritable(); await w.write(blob); await w.close();
        window.__status = `saved ${++n} in ${dir.name}/${SUB}`;
      }
      b.remove();
    } catch (e) { window.__status = 'error: ' + e.message; }
  };
  document.body.appendChild(b);
})();
