// Dashboard footage while measuring a sequence of parts (for the submission video).
//   Real bench:  node video/record_parts.js http://127.0.0.1:8000 out_dir
//                -> the script pauses before each part: swap it, press Enter.
//   Simulator:   SIM_PTY=/dev/pts/N node video/record_parts.js http://127.0.0.1:8767 out_dir
//                -> the part is swapped by writing "dut c|r <value>" to the simulator's pty.
const { chromium } = require('playwright');
const fs = require('fs');
const readline = require('readline');
const [URL = 'http://127.0.0.1:8000', OUT = '.'] = process.argv.slice(2);
const SIM = process.env.SIM_PTY;
// value used only by the simulator: the synthetic "measured" value from data/mock_validation_*.csv
const PARTS = [
  ['c', '100 pF C0G', 99.20e-12, 13], ['c', '1 µF film', 0.99687e-6, 12], ['c', '100 µF electrolytic', 101.26e-6, 12],
  ['r', '10 kΩ', 9984.2, 10], ['r', '1 MΩ', 998.7e3, 10], ['r', '100 MΩ', 100.93e6, 11],
];
const ask = (q) => new Promise(r => { const rl = readline.createInterface({ input: process.stdin, output: process.stdout }); rl.question(q, () => { rl.close(); r(); }); });
const CURSOR = fs.readFileSync(__dirname + '/record_dashboard.js', 'utf8').match(/const CURSOR = `([\s\S]*?)`;/)[1];
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, recordVideo: { dir: OUT, size: { width: 1920, height: 1080 } } });
  await ctx.addInitScript(CURSOR);
  const p = await ctx.newPage();
  const t0 = Date.now(); const marks = [];
  const wait = (ms) => p.waitForTimeout(ms);
  async function click(sel) { const bx = await p.locator(sel).first().boundingBox(); if (bx) await p.mouse.move(bx.x + bx.width / 2, bx.y + bx.height / 2, { steps: 20 }); await wait(200); await p.locator(sel).first().click({ force: true }); }
  await p.goto(URL); await p.mouse.move(900, 500); await wait(1200);
  let mode = null;
  for (const [m, label, val, secs] of PARTS) {
    if (m !== mode) {
      if (mode) { await click('#stopBtn'); await wait(600); }
      await click(m === 'c' ? '#modeC' : '#modeR'); await wait(600);
      await click(m === 'c' ? '#histC' : '#histR').catch(() => {});
    }
    if (SIM) fs.writeFileSync(SIM, `dut ${m} ${val}\n`); else await ask(`Insert ${label}, then press Enter `);
    await wait(1200);                      // let the last reading of the previous part land
    await click('#clearBtn').catch(() => {});
    try { await p.waitForSelector('#confirmOk', { state: 'visible', timeout: 4000 }); await wait(300); await click('#confirmOk'); await p.waitForSelector('#confirmOk', { state: 'hidden', timeout: 4000 }); } catch (e) { console.log('no confirm'); }
    await wait(700);
    await p.reload(); await wait(1500);    // fresh client-side statistics for the new part
    await p.evaluate(() => window.scrollTo(0, 0)); await wait(300);
    await p.mouse.move(700, 300, { steps: 10 });
    if (m !== mode) { await click('#startBtn'); mode = m; }
    marks.push([((Date.now() - t0) / 1000).toFixed(1), label]);
    await p.mouse.move(380, 250, { steps: 25 });
    await wait(secs * 1000);
  }
  await click('#stopBtn'); await wait(800);
  marks.push([((Date.now() - t0) / 1000).toFixed(1), 'end']);
  await ctx.close(); await b.close();
  fs.writeFileSync(OUT + '/marks.json', JSON.stringify(marks));
  console.log(marks);
})();
