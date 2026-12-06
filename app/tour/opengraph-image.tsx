import { readFile } from "node:fs/promises";
import path from "node:path";
import { ImageResponse } from "next/og";

// The link preview for /tour (01SCALE-V1-E0-60): the intro video's light poster at 1200×630, made from
// the poster at build time, so it follows every new recording without a step of its own.
export const alt = "01scale in 60 seconds: the intro video's end card";
export const size = { width: 1200, height: 630 };
export const contentType = "image/png";

export default async function Image() {
  const poster = await readFile(path.join(process.cwd(), "public/intro/poster-light.jpg"));
  const src = `data:image/jpeg;base64,${poster.toString("base64")}`;
  // The poster is 16:9; 1200 wide makes it 675 high, so 22px are trimmed top and bottom.
  return new ImageResponse(
    (
      <div style={{ display: "flex", width: "100%", height: "100%", overflow: "hidden" }}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={src} width={1200} height={675} style={{ marginTop: -22 }} alt="" />
      </div>
    ),
    size,
  );
}
