// 01SCALE-V1-E0-58: renders the intro video frame by frame, for one theme.
// Usage (run by scripts/video/make.sh): node scripts/video/render.js <light|dark>
// Reads the narration from script.json and its audio from $VIDEO_WORK/audio/<n>.wav; writes frames to
// $VIDEO_WORK/frames-<theme>/ and an ffmpeg concat list to $VIDEO_WORK/frames-<theme>.txt.
// Each frame is a screenshot of the real page, so text stays sharp; motion is rendered step by step at 30 fps.
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");

const theme = process.argv[2] || "light";
const DIR = __dirname;
const WORK = process.env.VIDEO_WORK || path.join(DIR, "..", "..", "video-out");
const OUT = path.join(WORK, "frames-" + theme);
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });
const BASE = process.env.VIDEO_BASE || "http://localhost:3100";
const FPS = 30;
const PAD = parseFloat(process.env.VIDEO_PAD || "0.2"); // silence after each line; make.sh pads the audio the same

const lines = JSON.parse(fs.readFileSync(path.join(DIR, "script.json"), "utf8"));
const durs = lines.map((_, i) =>
  parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path.join(WORK, "audio", `${i + 1}.wav`)]).toString()) + PAD,
);
// Scene start times, and caption chunks timed by character count.
const starts = durs.reduce((a, d, i) => (a.push(i ? a[i - 1] + durs[i - 1] : 0), a), []);
const captions = [];
lines.forEach((line, i) => {
  const parts = line.split(/(?<=[.:,])\s+/).map((s) => s.trim()).filter(Boolean);
  const chunks = [];
  for (const p of parts) {
    const last = chunks[chunks.length - 1];
    if (last && (last + " " + p).length <= 70 && last.length < 30) chunks[chunks.length - 1] = last + " " + p;
    else chunks.push(p);
  }
  const speech = durs[i] - PAD;
  const total = chunks.join("").length;
  let t = starts[i];
  chunks.forEach((c, j) => {
    const d = (c.length / total) * speech + (j === chunks.length - 1 ? PAD : 0);
    captions.push({ from: t, to: t + d, text: c });
    t += d;
  });
});

let n = 0; // frame files written
let now = 0; // seconds of video produced
const list = [];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 810 }, deviceScaleFactor: 4 / 3, colorScheme: theme });

  async function overlay() {
    await page.evaluate(() => {
      if (document.getElementById("vid-cap")) return;
      document.documentElement.style.scrollBehavior = "auto";
      const st = document.createElement("style");
      st.textContent = `.intro-video{display:none!important}.hero-grid{display:block!important}
        #vid-cap{pointer-events:none;position:fixed;left:50%;bottom:34px;transform:translateX(-50%);max-width:1100px;z-index:2147483647;
        background:rgba(10,12,30,.82);color:#fff;font:600 26px/1.35 Inter,system-ui,sans-serif;padding:12px 26px;border-radius:12px;text-align:center;
        box-shadow:0 6px 24px rgba(0,0,0,.25);letter-spacing:.1px}
        #vid-cap:empty{display:none}
        @media (prefers-color-scheme: dark){#vid-cap{background:rgba(255,255,255,.94);color:#0a0c1e;box-shadow:0 6px 28px rgba(0,0,0,.55)}}
        #vid-cur{position:fixed;z-index:2147483647;width:26px;height:26px;pointer-events:none;left:-50px;top:-50px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.4))}
        #vid-end{position:fixed;inset:0;pointer-events:none;z-index:2147483646;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;
        background:linear-gradient(135deg,#0a0fb8,#2f6bff);color:#fff;font-family:Inter,system-ui,sans-serif;opacity:0;transition:none}
        #vid-end b{font-size:84px;letter-spacing:-1.5px}#vid-end b span{color:#7fe3ff}#vid-end i{font-style:normal;font-size:30px;opacity:.9}`;
      document.head.appendChild(st);
      const c = document.createElement("div");
      c.id = "vid-cap";
      document.body.appendChild(c);
      const cur = document.createElement("div");
      cur.id = "vid-cur";
      cur.innerHTML = '<svg viewBox="0 0 24 24" width="26" height="26"><path d="M4 2l16 10-7 1.5L9.5 21z" fill="#fff" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/></svg>';
      document.body.appendChild(cur);
      const end = document.createElement("div");
      end.id = "vid-end";
      end.innerHTML = "<b>Platform &amp; Apps Portfolio</b><i>API-first · MCP for agents · Designed for humans &amp; agents</i>";
      document.body.appendChild(end);
    });
  }
  let cursor = { x: -50, y: -50 };
  async function go(url) {
    await page.goto(BASE + url, { waitUntil: "networkidle" });
    await page.waitForTimeout(300);
    await overlay();
    await setCursor(cursor.x, cursor.y);
  }
  async function setCursor(x, y) {
    cursor = { x, y };
    await page.evaluate(([x, y]) => {
      const c = document.getElementById("vid-cur");
      c.style.left = x + "px";
      c.style.top = y + "px";
    }, [x, y]);
  }
  function captionAt(t) {
    const c = captions.find((c) => t >= c.from - 1e-6 && t < c.to);
    return c ? c.text : "";
  }
  async function shot(dur) {
    const t = now + 0.001;
    await page.evaluate((txt) => (document.getElementById("vid-cap").textContent = txt), captionAt(t));
    const f = path.join(OUT, `${String(n++).padStart(5, "0")}.jpg`);
    await page.screenshot({ path: f, type: "jpeg", quality: 92 });
    list.push({ f, dur });
    now += dur;
  }
  // Hold the current view for d seconds, re-shooting when the caption changes.
  async function hold(d) {
    const end = now + d;
    while (end - now > 1e-4) {
      const nextB = captions.map((c) => c.from).filter((b) => b > now + 1e-4).sort((a, b) => a - b)[0] ?? Infinity;
      await shot(Math.min(end, nextB) - now);
    }
  }
  const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  async function animate(d, step) {
    const frames = Math.max(1, Math.round(d * FPS));
    for (let i = 1; i <= frames; i++) {
      await step(ease(i / frames));
      await shot(d / frames);
    }
  }
  async function scrollTo(y, d) {
    const y0 = await page.evaluate(() => window.scrollY);
    const max = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
    y = Math.max(0, Math.min(max, y));
    await animate(d, (k) => page.evaluate((v) => window.scrollTo(0, v), y0 + (y - y0) * k));
  }
  async function yOf(sel, offset = 90) {
    return page.evaluate(([s, o]) => {
      const el = document.querySelector(s);
      return el ? el.getBoundingClientRect().top + scrollY - o : 0;
    }, [sel, offset]);
  }
  async function yOfText(text, offset = 90) {
    const box = await page.getByText(text, { exact: true }).first().evaluate((el) => el.getBoundingClientRect().top + scrollY);
    return box - offset;
  }
  async function moveTo(locator, d) {
    const b = await locator.boundingBox();
    const x0 = cursor.x, y0 = cursor.y, x1 = b.x + b.width / 2, y1 = b.y + b.height / 2;
    await animate(d, (k) => setCursor(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k));
  }
  const left = (start) => starts[start] + durs[start] - now; // time left in scene

  // 1 · Home cover
  await go("/");
  await hold(1.4);
  await scrollTo(await yOfText("Working prototypes, built hands-on", 140), 1.6);
  await hold(left(0));

  // 2 · Who I am, In numbers, What leaders say
  await scrollTo(await yOfText("Who I am", 110), 1.2);
  await hold(1.4);
  await scrollTo(await yOf("#numbers-title"), 1.0);
  await hold(0.9);
  await scrollTo(await yOf("#recommendations-title"), 1.0);
  await hold(left(1));

  // 3 · Top navigation: open each menu
  await go("/");
  await setCursor(720, 400);
  const nav = page.locator(".site-header nav");
  await moveTo(nav.getByRole("link", { name: "Home" }), 0.8);
  await hold(0.3);
  for (const name of ["Products", "Platform", "How It's Built"]) {
    const btn = nav.getByRole("button", { name: new RegExp("^" + name.replace("'", ".")) });
    await moveTo(btn, 0.5);
    await btn.click();
    await page.waitForTimeout(150);
    await hold(name === "How It's Built" ? Math.max(0.6, left(2)) : 1.45);
    if (name !== "How It's Built") await btn.click();
  }

  // 4 · Platform Architecture
  await setCursor(-50, -50);
  await go("/platform/architecture");
  await hold(1.2);
  await scrollTo(await yOfText("The platform", 30), 1.5);
  await hold(left(3));

  // 5 · Platform Core, then one component
  await go("/platform/core");
  await hold(0.8);
  await scrollTo(150, 1.2);
  await hold(1.6);
  await go("/platform/core/gateway");
  await hold(left(4));

  // 6 · Services: Identity, then one module's sections
  await go("/products/services/identity");
  await hold(1.6);
  await setCursor(700, 700);
  const mod = page.getByRole("link", { name: /Login using AWS/ }).first();
  await moveTo(mod, 0.6);
  await hold(0.3);
  await setCursor(-50, -50);
  const secs = ["readme", "api-spec", "data-model", "schema"];
  for (const s of secs) {
    await go("/products/login-using-aws/" + s);
    await page.evaluate((y) => window.scrollTo(0, y), await page.evaluate(() => { const g = [...document.querySelectorAll(".side-tabs-group")].find((e) => e.offsetParent); return g ? g.getBoundingClientRect().top + scrollY - 110 : 0; }));
    await hold(s === "schema" ? left(5) : 1.5);
  }

  // 7 · DocFlow: the app page, then the clickable prototype
  await go("/products/docflow");
  await hold(1.0);
  await scrollTo(await yOfText("What each step adds over time", 40), 1.0);
  await hold(0.8);
  await go("/products/docflow/try");
  const click = async (name) => {
    await page.getByRole("button", { name }).first().click({ timeout: 8000 });
  };
  await click("Sign in");
  await page.waitForTimeout(1200);
  await click("Sign in");
  await page.waitForTimeout(1500);
  await page.evaluate(() => window.scrollTo(0, 0));
  await hold(1.4); // My documents
  await click("Try the sample invoice");
  await page.waitForTimeout(1500);
  await click("Continue");
  await page.waitForTimeout(400);
  await hold(1.4); // reading
  await page.waitForTimeout(2500);
  await click("Continue");
  await page.waitForTimeout(1500);
  const top = await yOfText("Check the flagged fields", 140).catch(() => 0);
  await page.evaluate((y) => window.scrollTo(0, y), top);
  await hold(1.6);
  const accept = page.locator("main button:not([disabled])", { hasText: /^Accept$/ }).first();
  await setCursor(1000, 760);
  await moveTo(accept, 0.6);
  await accept.click();
  await page.waitForTimeout(400);
  await hold(left(6));
  await setCursor(-50, -50);

  // 8 · How It's Built: Roadmap, Token Costs, Total Cost, Expensive Mistakes
  await go("/how-its-built");
  await page.evaluate(() => window.scrollTo(0, 120));
  await hold(1.1);
  await scrollTo(await page.evaluate(() => { const h = [...document.querySelectorAll("main h2")].find((e) => e.textContent.trim() === "Roadmap"); return h ? h.getBoundingClientRect().top + scrollY - 90 : 0; }), 0.9);
  await hold(0.4);
  const hib = ["/how-its-built/token-costs", "/how-its-built/total-projected-cost", "/how-its-built/expensive-mistakes"];
  for (const [i, u] of hib.entries()) {
    await go(u);
    await page.evaluate(() => window.scrollTo(0, 120));
    await hold(i === hib.length - 1 ? left(7) : 1.6);
  }

  // 9 · Back home, then the end card
  await go("/");
  await hold(1.3);
  await animate(0.5, (k) => page.evaluate((o) => (document.getElementById("vid-end").style.opacity = o), k));
  await hold(left(8));
  // The poster: the end card with no caption, shown on Home before the video is played.
  await page.evaluate(() => (document.getElementById("vid-cap").textContent = ""));
  await page.screenshot({ path: path.join(WORK, `poster-${theme}.jpg`), type: "jpeg", quality: 90 });

  await browser.close();
  const txt = list.map((x) => `file '${x.f}'\nduration ${x.dur.toFixed(5)}`).join("\n") + `\nfile '${list[list.length - 1].f}'\n`;
  fs.writeFileSync(path.join(WORK, `frames-${theme}.txt`), txt);
  console.log(theme, "frames", n, "seconds", now.toFixed(2), "audio", durs.reduce((a, b) => a + b).toFixed(2));
})();
