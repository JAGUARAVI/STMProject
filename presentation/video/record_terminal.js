// Replays a captured terminal session (terminal_session.json: real commands + their real output)
// as a 1920x1080 screen recording.   node video/record_terminal.js out_dir
const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2] || '.';
const session = JSON.parse(fs.readFileSync(__dirname + '/terminal_session.json', 'utf8'));
const html = `<html><body style="margin:0;background:#0d1117;font:21px/1.42 'JetBrains Mono',monospace;color:#e6edf3">
<div style="height:46px;background:#161b22;display:flex;align-items:center;padding-left:18px;gap:9px">
<span style="width:14px;height:14px;border-radius:7px;background:#f87171;display:inline-block"></span>
<span style="width:14px;height:14px;border-radius:7px;background:#fbbf24;display:inline-block"></span>
<span style="width:14px;height:14px;border-radius:7px;background:#4ade80;display:inline-block"></span>
<span style="color:#8b949e;margin-left:16px;font-size:17px">Code/STM32G474 — bash</span></div>
<pre id=t style="margin:0;padding:22px 30px;white-space:pre-wrap;word-break:break-all;height:990px;overflow:hidden"></pre></body></html>`;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, recordVideo: { dir: OUT, size: { width: 1920, height: 1080 } } });
  const p = await ctx.newPage();
  await p.setContent(html);
  const add = (s, cls) => p.evaluate(([s, cls]) => { const t = document.getElementById('t'); const sp = document.createElement('span');
    if (cls) sp.style.color = cls; sp.textContent = s; t.appendChild(sp); t.scrollTop = t.scrollHeight; }, [s, cls]);
  await p.waitForTimeout(700);
  for (const [cmd, lines] of session) {
    await add('$ ', '#4ade80');
    for (const ch of cmd) { await add(ch); await p.waitForTimeout(45 + Math.random() * 50); }
    await p.waitForTimeout(350); await add('\n');
    for (const ln of lines) {
      const col = /ok$/.test(ln) ? null : /passed/.test(ln) ? '#4ade80' : /^make|^cc /.test(ln) ? '#8b949e' : null;
      if (/ ok$/.test(ln)) { await add(ln.slice(0, -2)); await add('ok\n', '#4ade80'); }
      else await add(ln + '\n', col);
      await p.waitForTimeout(/ ok$/.test(ln) ? 140 : /^cc /.test(ln) ? 1600 : 60);
    }
    await p.waitForTimeout(900);
  }
  await p.waitForTimeout(1800);
  await ctx.close(); await b.close();
})();
