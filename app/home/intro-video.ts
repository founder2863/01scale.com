// The 60-second intro video on Home (01SCALE-V1-E0-58). The MP4s live in Vercel Blob, not in git;
// scripts/video/upload.mjs writes the URLs here after each recording (the "Intro video" GitHub
// Action opens a PR with them). Until the first upload the URLs are empty and Home shows no player.
export const introVideo = {
  recorded: "202612051528",
  light: "https://yvedqmhzvg8cdcfc.public.blob.vercel-storage.com/intro/202612051528-light.mp4",
  dark: "https://yvedqmhzvg8cdcfc.public.blob.vercel-storage.com/intro/202612051528-dark.mp4",
  posterLight: "/intro/poster-light.jpg",
  posterDark: "/intro/poster-dark.jpg",
};
