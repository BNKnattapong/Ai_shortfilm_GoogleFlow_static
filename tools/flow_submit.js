// Google Flow (flow.google.com) — fill the prompt box from a script, one shot at a time.
//
// 1. Open the project, switch the generator to: Image · 9:16 · Nano Banana 2.1 · x1 · thinking Low (0 credits).
// 2. Paste examples/<ep>/flow_scenes.js into the page console (defines window.__S and window.__SC).
// 3. Paste this file. Then for each shot k:  __put(k)  → press the REAL Enter key (keyboard, or a CDP key event
//    from a browser agent). Flow uses reCAPTCHA on submit, so the submit itself is a real keypress, not a script.
//    Wait ~2 s between shots; Flow queues them and renders several at once (~30-60 s each).
//
// The prompt box is a ProseMirror editor: execCommand('insertText') goes through its normal input handling,
// which is much faster than typing 1,100 characters per shot.
window.__put = (k, scene) => {
  const ed = document.querySelector('.ProseMirror');
  ed.focus();
  document.execCommand('selectAll');
  const text = 'SHOT ' + String(k).padStart(2, '0') + ': ' + window.__S + (scene ?? window.__SC[String(k)]);
  document.execCommand('insertText', false, text);
  return ed.innerText.length;
};

// Check progress: which shot numbers already have a finished image (scrolls the virtualised list).
window.__done = async () => {
  const sc = [...document.querySelectorAll('*')]
    .filter(e => e.scrollHeight > e.clientHeight + 200 && getComputedStyle(e).overflowY.match(/auto|scroll/))
    .sort((a, b) => b.scrollHeight - a.scrollHeight)[0];
  const done = new Set();
  for (let y = 0; y <= sc.scrollHeight; y += 300) {
    sc.scrollTop = y; await new Promise(r => setTimeout(r, 300));
    document.querySelectorAll('img').forEach(i => {
      if (!i.src.includes('/asb/')) return;
      let p = i;
      for (let d = 0; d < 12 && p; d++) {
        p = p.parentElement; if (!p) break;
        const ms = [...p.innerText.matchAll(/SHOT (\d\d):/g)];
        if (ms.length === 1) { done.add(+ms[0][1]); break; }
        if (ms.length > 1) break;
      }
    });
  }
  sc.scrollTop = 0;
  return [...done].sort((a, b) => a - b);
};
