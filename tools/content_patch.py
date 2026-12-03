"""Publish a cumulative, data-only Sajja manifest. This command does not run Gradle."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "content"
OUT = ROOT / "patches/v1"


def packed(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def object_hash(raw, limit):
    if not 0 < len(raw) <= limit:
        raise ValueError("Patch object exceeds the supported size")
    digest = hashlib.sha256(raw).hexdigest()
    target = OUT / "objects" / digest
    if not target.exists():
        target.write_bytes(raw)
    return digest


def prepare_slide(slide, images):
    if not isinstance(slide, dict) or set(slide) - {"text", "label", "pic", "caption", "base"}:
        raise ValueError("Unsupported slide field")
    for key in set(slide) - {"base"}:
        if not isinstance(slide[key], str) or not slide[key].strip():
            raise ValueError(key)
    if "base" in slide and (type(slide["base"]) != int or slide["base"] < 0):
        raise ValueError("Invalid base slide")
    pic = slide.get("pic", "")
    if pic.startswith("image:"):
        name = pic[6:]
        if not re.fullmatch(r"[a-z0-9_-]+\.webp", name) or not slide.get("caption"):
            raise ValueError("Supply a WebP name and an attribution caption")
        raw = (SOURCE / "images" / name).read_bytes()
        if raw[:4] != b"RIFF" or raw[8:12] != b"WEBP":
            raise ValueError(name)
        digest = object_hash(raw, 512 * 1024)
        images.add(digest)
        slide["pic"] = "patch:" + digest
    elif pic and (not re.fullmatch(r"(?:gallery/|scenes/)?[\w-]+\.webp", pic) or not (ROOT / "app/src/main/assets" / pic).is_file()):
        raise ValueError("Unknown bundled image: " + pic)


def main():
    (OUT / "objects").mkdir(parents=True, exist_ok=True)
    entries, images = {}, set()
    for p in sorted((SOURCE / "episodes").glob("*.json")):
        if not re.fullmatch(r"(?:ja-\d{3}|dhp-a-\d{2}-\d{2}|mirror|arrow|lute)\.(?:th|en)", p.stem):
            raise ValueError(p.name)
        doc = json.loads(p.read_text())
        if set(doc) == {"overrides"} and isinstance(doc["overrides"], dict):
            for index, slide in doc["overrides"].items():
                if not re.fullmatch(r"0|[1-9]\d{0,4}", index) or "base" in slide:
                    raise ValueError(index)
                prepare_slide(slide, images)
        elif set(doc) == {"slides"} and isinstance(doc["slides"], list) and doc["slides"]:
            for slide in doc["slides"]:
                prepare_slide(slide, images)
                if "base" not in slide and not {"text","label","pic"} <= set(slide):
                    raise ValueError("A new slide needs text, label and pic")
        else:
            raise ValueError(p.name)
        entries[p.stem] = object_hash(packed(doc), 512 * 1024)
    target = OUT / "index.json"
    old = json.loads(target.read_text()) if target.exists() else {}
    result = {"schema": 1, "episodes": entries, "images": sorted(images)}
    if all(result[k] == old.get(k) for k in result):
        print("Unchanged"); return
    result["revision"] = old.get("revision", 0) + 1
    target.write_bytes(packed(result))
    print("Content revision", result["revision"])


if __name__ == "__main__":
    main()
