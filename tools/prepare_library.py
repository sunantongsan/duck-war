"""Package pinned research texts as local, lazily loaded WebView assets."""
import argparse
import csv
import gzip
import hashlib
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "research/story-library"
REV = "f007f6cfb23182ca86cd86907fd0bdc7b07f4dab"
URL = f"https://codeload.github.com/tipitaka-md/tipitaka2500/zip/{REV}"


def write_js(path, name, data):
    path.write_text("window." + name + "=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dest", type=Path)
    parser.add_argument("--canon", type=Path, default=ROOT / "build" / (REV + ".zip"))
    args = parser.parse_args()
    dest = args.dest
    dest.mkdir(parents=True, exist_ok=True)
    if not args.canon.exists():
        with urlopen(URL, timeout=120) as source, args.canon.with_suffix(".part").open("wb") as output:
            shutil.copyfileobj(source, output)
        args.canon.with_suffix(".part").replace(args.canon)
    bank = {}
    with ZipFile(args.canon) as archive:
        # The immutable codeload archive uses a commit prefix; the research snapshot
        # taken from main has the same commit in its ZIP comment and a known digest.
        first = archive.namelist()[0].split("/")[0]
        snapshot = json.loads((RESEARCH / "source-fingerprints.json").read_text())["pali.zip"]
        if not (first.endswith(REV) and archive.comment.decode() == REV) and hashlib.sha256(args.canon.read_bytes()).hexdigest() != snapshot:
            raise ValueError("Unexpected canonical source revision")
        prefix = first + "/tipitaka/"
        for path in archive.namelist():
            if not path.startswith(prefix) or not path.endswith(".md"):
                continue
            body = archive.read(path).decode().split("\n[Go to previous")[0]
            heading = re.search(r"^# (.+)$", body, re.M)
            if heading:
                bank[path[len(prefix):]] = (heading[1], body[heading.end():].strip())
    if len(bank) != 20189:
        raise ValueError("Incomplete Pāli canon")
    groups = {r[2]: r[0] for r in list(csv.reader((RESEARCH / "canonical-narrative-index.csv").open(encoding="utf-8-sig")))[1:]}
    paths = sorted(bank)
    nav = []
    for first in range(0, len(paths), 80):
        chunk = {}
        for path in paths[first:first + 80]:
            idx = len(nav)
            title, body = bank[path]
            nav.append([path, title, groups.get(path, "")])
            chunk[idx] = re.sub(r"(?m)^\d+\\\. ", "", body).replace("_", "").replace("  \n", "\n")
        write_js(dest / f"p-{first//80}.js", "SajjaPages", chunk)
    if not groups.keys() <= bank.keys():
        raise ValueError("Unresolved canonical links")
    write_js(dest / "canon-index.js", "SajjaCanon", nav)
    path_idx = {p: i for i, p in enumerate(paths)}
    thai_passages = json.loads(gzip.decompress((RESEARCH / "thai-jataka-passages.json.gz").read_bytes()))
    catalog = []
    for meta in sorted([*RESEARCH.glob("dhp-*.json"), *RESEARCH.glob("ja-*.json")]):
        raw = gzip.decompress((RESEARCH / "text" / (meta.stem + ".jsonl.gz")).read_bytes())
        texts = {row["id"]: row for row in map(json.loads, raw.decode().splitlines())}
        for row in json.loads(meta.read_text()):
            key = row["id"]
            body = texts[key]
            if not (body["story"].strip() and body["verses"].strip()):
                raise ValueError(key)
            catalog.append([key,row["th"],row["en"],row["ref"],row["lesson_th"],row.get("thai_locator", ""),row.get("th_index", 0), int(row["pali_path"].split("/")[1]), bank[row["pali_path"]][0]])
            write_js(dest / (key + ".js"), "SajjaArticle", {
                "id": key, "summary":row.get("editor_summary_en", ""), "body":body["story"],
                "verses":body["verses"], "thaiSource":row["thai_source"], "source":row["source"],
                "thaiPassage":thai_passages.get(key,""), "pali":path_idx[row["pali_path"]]})
    if len({row[0] for row in catalog}) != 852:
        raise ValueError("Incomplete story library")
    write_js(dest / "index.js", "SajjaArchive", catalog)
    assets = ROOT / "app/src/main/assets"
    photos = json.loads((assets / "gallery/credits.json").read_text())
    sizes = {p.relative_to(assets).as_posix(): p.stat().st_size for p in assets.rglob("*.webp")}
    if any("gallery/" + p["id"] + ".webp" not in sizes for p in photos):
        raise ValueError("Missing illustration")
    write_js(dest / "art.js", "SajjaArt", {"photos": photos, "sizes": sizes})
    sample = json.loads((RESEARCH / "example-ja322.json").read_text())
    write_js(dest / "hare.js", "SajjaHare", sample["slides"])
    media = ROOT / "media"
    manifest = {}
    for file in sorted((media / "v1").rglob("*")):
        if file.is_file():
            source = file.read_bytes()
            manifest[file.relative_to(media).as_posix()] = (len(source), hashlib.sha256(source).hexdigest())
    (dest / "media.properties").write_text("".join(f"{key}={size} {digest}\n" for key,(size,digest) in manifest.items()))
    slides = json.loads((RESEARCH / "slides-ja002.json").read_text())
    for i in range(len(slides)):
        for name in [f"{i}.webp", f"ja-002-th-{i}.m4a", f"ja-002-en-{i}.m4a"]:
            if "v1/ja-002/" + name not in manifest:
                raise ValueError("Missing published media: " + name)
    write_js(dest / "water.js", "SajjaWater", slides)


if __name__ == "__main__":
    main()
