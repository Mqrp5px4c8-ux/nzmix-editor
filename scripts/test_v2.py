"""测试 v2 构建与审计."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nzmix_v2

plain = (pathlib.Path("work/plaintext/NZMIX_DIS_v314_stock.plain.bin")).read_bytes()
patched = nzmix_v2.build_v2(
    plain,
    drive={"effect": "彩虹", "rate": 2, "rgb_a": [255, 0, 0], "rgb_b": [0, 255, 0]},
    park={"effect": "常亮", "rate": 0, "rgb_a": [0, 255, 0], "rgb_b": [0, 0, 255]},
    threshold=1345,
)
print("plain len:", len(plain))
print("patched len:", len(patched))
ok, diffs = nzmix_v2.audit_patch(plain, patched, v1=False)
print("audit_patch:", "PASS" if ok else "FAIL")
print("diffs:", diffs)
print("engine region:", nzmix_v2.ENGINE_REGION)
print("BLE_PATCH:", hex(nzmix_v2.BLE_PATCH))
print("THRESHOLD:", hex(nzmix_v2.THRESHOLD))
print("CFG_DRIVE:", hex(nzmix_v2.CFG_DRIVE))
print("CFG_PARK:", hex(nzmix_v2.CFG_PARK))
