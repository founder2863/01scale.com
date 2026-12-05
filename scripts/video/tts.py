"""01SCALE-V1-E0-58: speaks each line of the intro video's narration with Kokoro, locally.

Usage (run by scripts/video/make.sh): python3 scripts/video/tts.py <work dir> <model dir>
Writes <work dir>/audio/<n>.wav, one file per line of scripts/video/script.json, and prints each
line's length in seconds. The model runs on this machine, so the script is never sent to a service.
"""

import json
import sys
from pathlib import Path

import soundfile as sf
from kokoro_onnx import Kokoro

VOICE = "am_eric"  # chosen by Nikhil on 22 Nov 2026 (fits the script into 60 seconds)
SPEED = 1.3  # with 0.2 s between lines, the approved script runs about 60 seconds

# How a word is spelled for the voice, so it is said the way a person would say it.
SAY = {"01scale": "zero-one scale", "MCP": "M C P", "LLM": "L L M", "P2PFlow": "P-2-P Flow"}


def main() -> None:
    work, models = Path(sys.argv[1]), Path(sys.argv[2])
    lines = json.loads((Path(__file__).parent / "script.json").read_text())
    kokoro = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
    (work / "audio").mkdir(parents=True, exist_ok=True)
    lengths = []
    for i, line in enumerate(lines, start=1):
        for word, spoken in SAY.items():
            line = line.replace(word, spoken)
        samples, rate = kokoro.create(line, voice=VOICE, speed=SPEED, lang="en-us")
        sf.write(work / "audio" / f"{i}.wav", samples, rate)
        lengths.append(round(len(samples) / rate, 2))
    print("line lengths (s):", lengths, "speech total:", round(sum(lengths), 2))


if __name__ == "__main__":
    main()
