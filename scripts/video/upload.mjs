// 01SCALE-V1-E0-58: uploads the two intro MP4s to Vercel Blob and writes their URLs into
// app/home/intro-video.ts, the only place the site reads them from.
//
// Usage: BLOB_READ_WRITE_TOKEN=… node scripts/video/upload.mjs
// Run by the "Intro video" GitHub Action, which installs @vercel/blob for this step only (it is not a
// dependency of the site). Each recording gets its own file names (intro/<stamp>-<theme>.mp4), so a
// browser or the CDN never serves an old cut under a new page. The token is read from the environment
// and never printed.
import { put } from "@vercel/blob";
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const work = process.env.VIDEO_WORK || path.join(root, "video-out");
if (!process.env.BLOB_READ_WRITE_TOKEN) {
  console.error("BLOB_READ_WRITE_TOKEN is not set: add it as a GitHub Actions secret (story 01SCALE-V1-E0-58).");
  process.exit(1);
}

const stamp = new Date().toISOString().slice(0, 16).replace(/[-:T]/g, "");
const urls = {};
for (const theme of ["light", "dark"]) {
  const body = await readFile(path.join(work, `intro-${theme}.mp4`));
  const blob = await put(`intro/${stamp}-${theme}.mp4`, body, {
    access: "public",
    contentType: "video/mp4",
    addRandomSuffix: false,
    cacheControlMaxAge: 31536000, // a recording never changes under its name
  });
  urls[theme] = blob.url;
  console.log(`${theme}: ${blob.url} (${(body.length / 1e6).toFixed(1)} MB)`);
}

const file = path.join(root, "app", "home", "intro-video.ts");
const source = await readFile(file, "utf8");
const updated = source
  .replace(/recorded: "[^"]*"/, `recorded: "${stamp}"`)
  .replace(/light: "[^"]*"/, `light: "${urls.light}"`)
  .replace(/dark: "[^"]*"/, `dark: "${urls.dark}"`);
await writeFile(file, updated);
console.log("Updated app/home/intro-video.ts");
