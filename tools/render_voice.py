"""Regenerate the bundled clips with local Thai Kokoro and English Piper models."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "app/src/main/assets"
def save_clip(samples, rate, target):
    if len(samples) < rate or not np.isfinite(samples).all() or np.max(abs(samples)) < 0.01:
        raise ValueError("Empty narration: " + str(target))
    pcm = (np.clip(samples, -1, 1) * 32767).astype('<i2')
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(rate),
                    "-ac", "1", "-i", "pipe:0", "-c:a", "aac", "-b:a", "56k", "-movflags",
                    "+faststart", str(target)], input=pcm.tobytes(), check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=["th", "en"])
    parser.add_argument("models", type=Path)
    parser.add_argument("--hare", action="store_true", help="Render the five illustrated Jātaka slides")
    parser.add_argument("--water", action="store_true", help="Render the downloadable Vaṇṇupatha story")
    args = parser.parse_args()
    stories = json.loads(subprocess.check_output(["node", "-p",
        "JSON.stringify(require('./app/src/main/assets/stories.js'))"], cwd=ROOT))
    if args.hare:
        sample = json.loads((ROOT / "research/story-library/example-ja322.json").read_text())
        stories = [{"id": sample["id"], args.language: {"lines": [
            slide["narration_" + args.language] for slide in sample["slides"]]}}]
    if args.water:
        slides = json.loads((ROOT / "research/story-library/slides-ja002.json").read_text())
        stories = [{"id": "ja-002", args.language: {"lines": [s["narration_" + args.language] for s in slides]}}]
    if args.language == "th":
        from fastthaig2p import TTS
        narrator = TTS(args.models / "kokoro_thai.onnx", args.models / "thai_som.npy",
                       config_path=args.models / "config.json", intra_op_threads=2, speed=0.95)
    else:
        from piper import PiperVoice
        narrator = PiperVoice.load(str(args.models / "en_US-ljspeech-medium.onnx"))
    dest = ROOT / "media/v1/ja-002" if args.water else ASSETS / "audio"
    dest.mkdir(exist_ok=True)
    for story in stories:
        for i, line in enumerate(story[args.language]["lines"]):
            path = dest / f"{story['id']}-{args.language}-{i}.m4a"
            if args.language == "th":
                samples, rate = narrator.generate(line), narrator.sample_rate
            else:
                chunks = list(narrator.synthesize(line))
                samples = np.concatenate([chunk.audio_float_array for chunk in chunks])
                rate = chunks[0].sample_rate
            save_clip(samples, rate, path)
            print(path.name, round(len(samples) / rate, 1), flush=True)


if __name__ == "__main__":
    main()
