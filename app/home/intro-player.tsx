"use client";

import { useEffect, useState } from "react";
import { introVideo } from "./intro-video";

// The intro video in the Home hero (01SCALE-V1-E0-58). It downloads nothing until it is played
// (preload="none"), never autoplays, and plays the dark recording in dark mode and the light one in
// light mode. The captions are burned in, so it also works muted.
export function IntroVideo() {
  if (!introVideo.light || !introVideo.dark) return null; // not uploaded yet: no player
  return <Player />;
}

function Player() {
  const [dark, setDark] = useState(false);
  const [failed, setFailed] = useState(false);

  // The poster follows the colour scheme; the <source media> below picks the matching recording.
  useEffect(() => {
    const query = window.matchMedia("(prefers-color-scheme: dark)");
    const update = () => setDark(query.matches);
    update();
    query.addEventListener("change", update);
    return () => query.removeEventListener("change", update);
  }, []);

  return (
    <figure className="intro-video">
      <video
        controls
        preload="none"
        playsInline
        poster={dark ? introVideo.posterDark : introVideo.posterLight}
        aria-label="Watch the 60-second tour of 01scale, with captions"
      >
        <source src={introVideo.dark} type="video/mp4" media="(prefers-color-scheme: dark)" />
        <source src={introVideo.light} type="video/mp4" onError={() => setFailed(true)} />
      </video>
      <figcaption>{failed ? "Video unavailable" : "Watch the 60-second tour"}</figcaption>
    </figure>
  );
}
