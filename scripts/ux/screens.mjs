// Screenshots pages at the widths and themes the UX review checks (CORE-V1-E21-02).
// Usage: node scripts/ux/screens.mjs <base-url> <out-dir> <path> [<path> ...]
// Example: node scripts/ux/screens.mjs http://localhost:3000 /tmp/ux /products/login-using-aws/ui-components
// Writes <out-dir>/<page>-<width>-<theme>.png and prints, per shot, whether the page
// scrolls sideways and any console errors, as JSON lines.
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";

// require() so a globally installed Playwright (NODE_PATH) is found too.
const { chromium } = createRequire(import.meta.url)("playwright");

const [base, out, ...paths] = process.argv.slice(2);
if (!base || !out || paths.length === 0) {
  console.error("Usage: node scripts/ux/screens.mjs <base-url> <out-dir> <path> [<path> ...]");
  process.exit(1);
}
mkdirSync(out, { recursive: true });

const widths = [320, 768, 1440];
const themes = ["light", "dark"];
const browser = await chromium.launch();
for (const path of paths) {
  const name = path.replace(/^\/|\/$/g, "").replace(/[^a-z0-9]+/gi, "-") || "home";
  for (const theme of themes) {
    for (const width of widths) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, colorScheme: theme });
      const page = await context.newPage();
      const errors = [];
      page.on("console", (m) => m.type() === "error" && errors.push(m.text()));
      page.on("pageerror", (e) => errors.push(String(e)));
      await page.goto(new URL(path, base).toString(), { waitUntil: "networkidle" });
      const scrollsSideways = await page.evaluate(
        () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
      );
      const file = `${out}/${name}-${width}-${theme}.png`;
      await page.screenshot({ path: file, fullPage: true });
      console.log(JSON.stringify({ path, width, theme, file, scrollsSideways, errors }));
      await context.close();
    }
  }
}
await browser.close();
