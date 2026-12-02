// Scripted screen recording of the live dashboard for the demo video.
//   node video/record_dashboard.js http://127.0.0.1:8000 /dev/ttyACM0 out_dir
// Works against the real board (dashboard.py --port ...) or host/sim_device.py.
const { chromium } = require('playwright');
const [URL = 'http://127.0.0.1:8000', PORT = '/dev/ttyACM0', OUT = '.'] = process.argv.slice(2);
const CURSOR = `
  (() => { const c = document.createElement('div'); c.id='__cur';
    Object.assign(c.style,{position:'fixed',left:'0',top:'0',width:'22px',height:'22px',borderRadius:'50%',
      background:'rgba(37,99,235,.35)',border:'2px solid #2563EB',zIndex:99999,pointerEvents:'none',transform:'translate(-50%,-50%)',transition:'width .1s,height .1s'});
    document.addEventListener('mousemove',e=>{c.style.left=e.clientX+'px';c.style.top=e.clientY+'px'},true);
    document.addEventListener('mousedown',()=>{c.style.width='14px';c.style.height='14px'},true);
    document.addEventListener('mouseup',()=>{c.style.width='22px';c.style.height='22px'},true);
    document.addEventListener('DOMContentLoaded',()=>document.body.appendChild(c)); if(document.body) document.body.appendChild(c);
    const st=document.createElement('style'); st.textContent='html{zoom:1.12}'; document.documentElement.appendChild(st);
  })();`;
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, recordVideo: { dir: OUT, size: { width: 1920, height: 1080 } } });
  await ctx.addInitScript(CURSOR);
  const p = await ctx.newPage();
  const t0 = Date.now(); const marks = [];
  const mark = (m) => { marks.push([((Date.now() - t0) / 1000).toFixed(1), m]); };
  const wait = (ms) => p.waitForTimeout(ms);
  async function moveTo(sel, steps = 25) {
    const bx = await p.locator(sel).first().boundingBox();
    if (!bx) { console.log('no box', sel); return; }
    await p.mouse.move(bx.x + bx.width / 2, bx.y + bx.height / 2, { steps });
    await wait(250);
  }
  async function click(sel) { await moveTo(sel); await p.mouse.down(); await wait(90); await p.mouse.up(); await p.locator(sel).first().click({ force: true }).catch(() => {}); }
  async function scrollTo(y, ms = 1200) {
    await p.evaluate(([y, ms]) => new Promise(r => { const y0 = scrollY, t0 = performance.now();
      const f = t => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2*k*k : 1 - Math.pow(-2*k + 2, 2) / 2; scrollTo(0, y0 + (y - y0) * e); k < 1 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); }), [y, ms]);
  }
  async function scrollToSel(sel, off = 80) { const y = await p.evaluate(([s, o]) => { const e = document.querySelector(s); return e.getBoundingClientRect().top + scrollY - o; }, [sel, off]); await scrollTo(y); }

  await p.goto(URL); await p.mouse.move(960, 540); await wait(1500);
  mark('connect');
  // dashboard.py was started with --port, so the link is already live; just point at the badge
  await p.mouse.move(1700, 45, { steps: 30 }); await wait(2500);
  mark('cmode');
  await click('#modeC'); await wait(700);
  await moveTo('text=Send RC charge curves'); await p.mouse.down(); await wait(80); await p.mouse.up(); await p.evaluate(() => { const c = document.getElementById('curveToggle'); if (!c.checked) c.click(); }); await wait(500);
  await click('#startBtn'); await wait(9000);
  mark('reading'); await moveTo('#startBtn'); await p.mouse.move(400, 260, { steps: 30 }); await wait(5000);
  mark('history'); await scrollToSel('#histC', 120); await wait(5000);
  mark('samples'); await scrollTo(await p.evaluate(() => scrollY + 470)); await wait(7000);
  mark('cal'); await scrollTo(await p.evaluate(() => scrollY + 380)); await wait(5000);
  await scrollTo(0); await wait(800);
  mark('bias'); await click('#prechargeBtn'); await wait(1200);
  await click('#confirmOk'); await wait(6000);
  await click('#dischargeBtn'); await wait(4500);
  mark('rmode'); await click('#stopBtn'); await wait(800);
  await click('#modeR'); await wait(800); await click('#histR').catch(() => {}); await click('#startBtn'); await wait(9000);
  await scrollTo(await p.evaluate(() => scrollY + 900)); await wait(5000);
  mark('console'); await scrollTo(await p.evaluate(() => document.body.scrollHeight)); await wait(800);
  await click('#cmdInput'); await p.type('#cmdInput', 'stat', { delay: 90 }); await click('#cmdSend'); await wait(2500);
  await click('#cmdInput'); await p.type('#cmdInput', 'status', { delay: 90 }); await click('#cmdSend'); await wait(3000);
  mark('csv'); await moveTo('text=Download CSV'); await wait(2500);
  mark('end');
  await ctx.close(); await b.close();
  require('fs').writeFileSync(OUT + '/marks.json', JSON.stringify(marks));
  console.log(marks);
})();
