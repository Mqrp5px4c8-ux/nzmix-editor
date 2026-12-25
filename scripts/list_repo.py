"""列出仓库 assets 中的 NZMIX 固件并核对 SHA-256."""
import hashlib
import pathlib

ROOT = pathlib.Path(r"NinebotDebug_repo/NinebotDebug-main")

print("root exists:", ROOT.exists())
assets = ROOT / "app" / "src" / "main" / "assets"
print("assets exists:", assets.exists())

if assets.exists():
    for x in sorted(assets.iterdir()):
        if x.is_file():
            data = x.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            print(f"  {x.name}  size={len(data)}  sha256={sha[:8]}")

print("---- NZMIX related files in repo ----")
for pat in ("*NZMIX*", "*nzmix*"):
    for p in sorted(ROOT.rglob(pat)):
        print(" ", p.relative_to(ROOT), p.stat().st_size)
