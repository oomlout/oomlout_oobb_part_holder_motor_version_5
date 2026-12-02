"""Create a browsable OOBB motor-holder taxonomy from active catalogue records."""
from collections import defaultdict
from pathlib import Path
import hashlib
import os
import re
import shutil
from urllib.parse import quote

import yaml
import working_3mf

ROOT = Path(__file__).resolve().parent
NAV = ROOT / "navigation_oobb"
START = "<!-- oobb-navigation:start -->"
END = "<!-- oobb-navigation:end -->"


def rel(target, source):
    return quote(os.path.relpath(target, source).replace("\\", "/"), safe="/._-")


def update(page, body):
    old = page.read_text(encoding="utf-8") if page.exists() else ""
    block = START + "\n" + body.rstrip() + "\n" + END
    if START in old or END in old:
        if old.count(START) != 1 or old.count(END) != 1 or old.index(START) > old.index(END):
            raise ValueError(f"Invalid navigation markers in {page}")
        text = old[:old.index(START)] + block + old[old.index(END) + len(END):]
    else:
        text = block + ("\n\n" + old if old else "")
    page.write_text(text.rstrip() + "\n", encoding="utf-8")


def natural(text):
    return [int(s) if s.isdigit() else s.lower() for s in re.split(r"(\d+)", text)]


def main(**kwargs):
    children = defaultdict(set)
    leaves = {}
    for ident, option in working_3mf.active_designs():
        segments = [option[f"taxonomy_{i}"] for i in range(1, 16) if option.get(f"taxonomy_{i}")]
        if not segments or any(not re.fullmatch(r"[A-Za-z0-9_.-]+", s) or s in (".", "..") for s in segments):
            raise ValueError(f"Unsafe taxonomy for {ident}")
        folder = NAV
        for segment in segments:
            children[folder].add(segment)
            folder = folder / segment
        if folder in leaves:
            raise ValueError(f"Duplicate navigation leaf: {folder}")
        leaves[folder] = ident
    for folder, ident in leaves.items():
        folder.mkdir(parents=True, exist_ok=True)
        part = ROOT / "parts" / ident
        src = part / "3dpr.stl"
        if not src.is_file():
            raise FileNotFoundError(src)
        dest = folder / "3dpr.stl"
        if not dest.exists() or hashlib.sha256(src.read_bytes()).digest() != hashlib.sha256(dest.read_bytes()).digest():
            shutil.copyfile(src, dest)
        (folder / "oomp_id.txt").write_text(ident + "\n", encoding="utf-8")
        update(folder / "README.md", f"# {ident.replace('_', ' ').title()}\n\n[Open part and details]({rel(part, folder)}/)\n\nFull OOMP ID: `{ident}`")
    for folder, segments in children.items():
        folder.mkdir(parents=True, exist_ok=True)
        lines = ["# " + ("OOBB motor holder catalogue" if folder == NAV else folder.name.replace("_", " ").title()), "", "Choose a category:", ""]
        for segment in sorted(segments, key=natural):
            target = folder / segment
            if target in leaves:
                part = ROOT / "parts" / leaves[target]
                lines.append(f"- [{segment.replace('_', ' ')}]({rel(part, folder)}/)")
            else:
                lines.append(f"- [{segment.replace('_', ' ')}]({quote(segment)}/)")
        update(folder / "README.md", "\n".join(lines))
    print(f"Published {len(leaves)} navigation leaves")


if __name__ == "__main__":
    main()
