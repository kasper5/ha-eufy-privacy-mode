"""Build the manual install ZIP from the integration directory only."""
import argparse
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--tag")
tag = parser.parse_args().tag
component = root / "custom_components" / "eufy_privacy_mode"
manifest = json.loads((component / "manifest.json").read_text())
version = manifest["version"]
if component.name != manifest["domain"] or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
    raise SystemExit("Check manifest domain and version")
for path in [root / "hacs.json", *component.rglob("*.json")]:
    json.loads(path.read_text())
for name in ("__init__.py", "config_flow.py", "brand/icon.png", "brand/logo.png", "translations/en.json", "worker.mjs"):
    if not (component / name).is_file():
        raise SystemExit(f"Missing file: {name}")
out = root / "dist"
out.mkdir(exist_ok=True)
if tag is not None:
    if tag != f"v{version}":
        raise SystemExit("Tag must match manifest version")
    sections = (root / "CHANGELOG.md").read_text().split("\n## ")
    notes = [part.partition("\n")[2].strip() for part in sections if part.partition("\n")[0] == version]
    if len(notes) != 1 or not notes[0]:
        raise SystemExit("Add one changelog section for this version")
    (out / "notes.md").write_text(notes[0] + "\n")

archive = out / f"{component.name}-v{version}.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as z:
    for path in sorted(component.rglob("*")):
        if path.is_file() and (
            path.suffix in {".json", ".py", ".png", ".yaml", ".mjs"}
            or path.name in {"LICENSE", "LICENSE.upstream", "LICENSE.jpeg-js"}
        ):
            if path.is_symlink() or path.name.startswith(".") or path.name == "secrets.yaml":
                raise SystemExit(f"Refusing unexpected file: {path.name}")
            z.write(path, path.relative_to(root))
print(archive.name)
