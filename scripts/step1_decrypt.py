"""解密 NZMIX 三个固件并核对明文哈希."""
import hashlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ninebot_tea

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "NinebotDebug_repo" / "NinebotDebug-main" / "app" / "src" / "main" / "assets"
OUT = ROOT / "work" / "plaintext"
OUT.mkdir(parents=True, exist_ok=True)

FILES = [
    "NZMIX_DIS_v314_stock.bin",
    "NZMIX_DIS_v314_displayv4.bin",
    "NZMIX_DIS_ThirdParty_PurpleStrobe.bin",
]

# 上一个会话记录的原厂明文 SHA-256（期望值）
EXPECT_STOCK_PLAIN = "ee60df47c1985ae3d30fab42881c43b378d1c4472060e0b5db9b44b0ff2f3b44"

for name in FILES:
    enc = (ASSETS / name).read_bytes()
    try:
        plain = ninebot_tea.decrypt(enc)
    except ValueError as e:
        print(f"{name}: 解密失败 -> {e}")
        continue
    sha = hashlib.sha256(plain).hexdigest()
    out_path = OUT / (name[:-4] + ".plain.bin")
    out_path.write_bytes(plain)
    print(f"{name}: 明文 {len(plain)}B  sha256={sha[:16]}...  -> {out_path.name}")
    # 回环自检：重新加密必须逐字节还原
    re_enc = ninebot_tea.encrypt(plain)
    ok = re_enc == enc
    print(f"  回环加密自检: {'PASS ✓' if ok else 'FAIL ✗'}")

stock_sha = hashlib.sha256((OUT / "NZMIX_DIS_v314_stock.plain.bin").read_bytes()).hexdigest()
print()
print("原厂明文哈希与记录一致:", "PASS ✓" if stock_sha == EXPECT_STOCK_PLAIN else f"FAIL ✗ ({stock_sha})")
