"""生成 v2 预设固件: 行驶彩虹(红->绿)+停车常亮(绿->蓝)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nzmix_v2

plain = (pathlib.Path("work/plaintext/NZMIX_DIS_v314_stock.plain.bin")).read_bytes()
v2 = nzmix_v2.build_v2(
    plain,
    drive={"effect": "彩虹", "rate": 2, "rgb_a": [255, 0, 0], "rgb_b": [0, 255, 0]},
    park={"effect": "常亮", "rate": 0, "rgb_a": [0, 255, 0], "rgb_b": [0, 0, 255]},
    threshold=1345,
)
# 加密
enc = nzmix_v2.to_encrypted(v2)
# 写入
pathlib.Path("work/NZMIX_DIS_v314_ng02_rainbow_park_blue.bin").write_bytes(enc)
# 校验
plain2 = nzmix_v2.from_encrypted(enc)
ok, diffs = nzmix_v2.audit_patch(plain, plain2, v1=False)
print("加密/解密回环:", "PASS" if ok and diffs == [] else "FAIL")
print("输出:", "work/NZMIX_DIS_v314_ng02_rainbow_park_blue.bin")
