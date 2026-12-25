"""NZMIX 灯效固件构建库.

v1: 第三方"紫色爆闪"画布的参数化复刻 (52B 画布 + 阈值 + 可选 boost)
v2: 原地灯效引擎 (0x7652-0x7757 引擎+NG02 配置块), 行驶/停车分控

补丁点全部经静态/动态验证; apply 之后调用 audit_patch 做改动范围强校验.
"""
import json
import pathlib
import struct
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ninebot_tea

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "work"

# ---- 布局常量 (与 scripts/nzmix_engine.py 一致) ----
CANVAS = 0x08007652              # v1 画布 / v2 引擎入口
CANVAS_END = 0x08007686
ENGINE_REGION = (0x08007652, 0x08007758)  # v2: 引擎+配置块 [start, end)
BLE_PATCH = 0x08007650          # 原厂 ble 0x7686 -> nop (仅 v2)
THRESHOLD = 0x08007938          # 32 位字面量, 低 16 位有效
BOOST = 0x080140A7              # 第三方包附带 (可选, 默认不写)
STOCK_DARK_TAIL = 0x080075DC

_v2meta = json.loads((WORK / "engine_v2.json").read_text(encoding="utf-8"))
ENGINE_CODE = bytes.fromhex(_v2meta["code"])
CFG_DRIVE = _v2meta["drive_addr"]
CFG_PARK = _v2meta["park_addr"]
MAGIC = b"NG02"
VERSION = 2
HDR_SIZE = 8

EFFECT_NAMES = {0: "爆闪", 1: "常亮", 2: "呼吸", 3: "彩虹", 4: "探针", 5: "熄灭"}
EFFECT_IDS = {v: k for k, v in EFFECT_NAMES.items()}
RATE_MAX = {0: 7, 1: 0, 2: 3, 3: 3, 4: 3}   # 各效果的速率位上限

# v1 画布模板 (来自第三方爆闪固件明文 0x7652-0x7686)
V1_TEMPLATE = bytes.fromhex(
    "00bf00bf00bf00bfd97b491cd973890607d4802159721973002199725973"
    "ff21b1e7b2e700bf00bf00bf00bf00bf00bf00bf00bf")


def profile_bytes(effect, rate=0, rgb_a=(255, 255, 255), rgb_b=(255, 255, 255)):
    """单配置 8 字节: 效果, 速率位, A色RGB(模式字节=1), B色RGB(模式字节=0)."""
    eid = EFFECT_IDS[effect] if isinstance(effect, str) else effect
    if eid not in EFFECT_NAMES:
        raise ValueError(f"未知效果 {effect}")
    if eid in RATE_MAX and not (0 <= rate <= RATE_MAX[eid]):
        raise ValueError(f"效果 {EFFECT_NAMES[eid]} 速率位须 0-{RATE_MAX[eid]}, 得到 {rate}")
    rgb_a = tuple(int(x) & 0xFF for x in rgb_a)
    rgb_b = tuple(int(x) & 0xFF for x in rgb_b)
    return bytes([eid, rate & 0xFF, *rgb_a, *rgb_b])


def build_v2(stock_plain, drive, park, threshold=0, boost=False):
    """构建 v2 明文. drive/park 为 8 字节 profile (见 profile_bytes) 或 dict 参数."""
    def norm(x):
        if isinstance(x, dict):
            return profile_bytes(**x)
        if isinstance(x, tuple) and not isinstance(x[0], int):
            return profile_bytes(*x)
        if isinstance(x, tuple):
            return profile_bytes(x[0], x[1], x[2], x[3])
        return bytes(x)
    drive, park = norm(drive), norm(park)
    assert len(drive) == len(park) == 8
    buf = bytearray(stock_plain)
    assert len(buf) == 0x19004
    # 原厂 ble -> nop
    buf[BLE_PATCH:BLE_PATCH + 2] = b"\x00\xbf"
    # 引擎代码
    buf[ENGINE_REGION[0]:ENGINE_REGION[0] + len(ENGINE_CODE)] = ENGINE_CODE
    # 配置块: NG02 头(8B) + 行驶(8B) + 停车(8B), 其余清零到区尾
    hdr = MAGIC + bytes([VERSION, 1 if boost else 0, 0, 0])
    buf[CFG_DRIVE - HDR_SIZE:CFG_DRIVE] = hdr
    buf[CFG_DRIVE:CFG_DRIVE + 8] = drive
    buf[CFG_PARK:CFG_PARK + 8] = park
    tail0 = CFG_PARK + 8
    buf[tail0:ENGINE_REGION[1]] = bytes(ENGINE_REGION[1] - tail0)
    # 停车阈值字面量 (低 16 位)
    buf[THRESHOLD:THRESHOLD + 4] = struct.pack("<I", int(threshold) & 0xFFFF)
    if boost:
        buf[BOOST] = 0xE0
    return bytes(buf)


def parse_v2(plain):
    """解析 v2 明文配置 (供编辑器导入/校验)."""
    cfg_base = CFG_DRIVE - HDR_SIZE
    if bytes(plain[cfg_base:CFG_DRIVE])[:4] != MAGIC:
        return None
    d = bytes(plain[CFG_DRIVE:CFG_DRIVE + 8])
    p = bytes(plain[CFG_PARK:CFG_PARK + 8])
    thr = struct.unpack_from("<I", plain, THRESHOLD)[0] & 0xFFFF
    return {
        "magic_ok": True,
        "version": plain[cfg_base + 4],
        "boost": plain[BOOST] == 0xE0,
        "threshold": thr,
        "drive": {"effect": d[0], "rate": d[1], "rgb_a": list(d[2:5]), "rgb_b": list(d[5:8])},
        "park": {"effect": p[0], "rate": p[1], "rgb_a": list(p[2:5]), "rgb_b": list(p[5:8])},
    }


# ---- v1 (第三方爆闪复刻) ----

def v1_rate_hw(rate_bit):
    """lsls r1, r1, #imm5 硬件编码: hw = (imm5<<6)|9, imm5 = 31 - bit."""
    imm5 = 31 - rate_bit
    return ((imm5 & 0x1F) << 6) | 0x09


def build_v1(stock_plain, rgb, rate_bit=5, threshold=0, solid=False, boost=False, b_direct=False):
    """v1 画布复刻. rgb=(R,G,B).

    b_direct=False (默认): B 通道按精确 RGB 输出 (B_imm = B-0x7c).
    b_direct=True: B_imm=B 原样写入 movs (第三方原版紫色的写法, 实际输出 B=0x7b).
    """
    buf = bytearray(stock_plain)
    assert len(buf) == 0x19004
    buf[CANVAS:CANVAS_END] = V1_TEMPLATE
    r, g, b = (int(x) & 0xFF for x in rgb)
    b_imm = b if b_direct else (b - 0x7C) & 0xFF
    buf[CANVAS + 0x12:CANVAS + 0x14] = struct.pack("<H", 0x2100 | r)      # movs r1,#R
    buf[CANVAS + 0x18:CANVAS + 0x1A] = struct.pack("<H", 0x2100 | g)      # movs r1,#G
    buf[CANVAS + 0x1E:CANVAS + 0x20] = struct.pack("<H", 0x2100 | b_imm)  # movs r1,#B
    hw = v1_rate_hw(rate_bit)
    buf[CANVAS + 0x0E:CANVAS + 0x10] = struct.pack("<H", hw)              # lsls r1,r1,#imm5
    buf[CANVAS + 0x10:CANVAS + 0x12] = b"\x00\xbf" if solid else b"\x07\xd4"  # bmi->nop / 保留
    buf[THRESHOLD:THRESHOLD + 4] = struct.pack("<I", int(threshold) & 0xFFFF)
    if boost:
        buf[BOOST] = 0xE0
    return bytes(buf)


# ---- 校验 ----

def _regions(v1):
    s, e = (CANVAS, CANVAS_END) if v1 else ENGINE_REGION
    out = [(s, e), (THRESHOLD, THRESHOLD + 2), (BOOST, BOOST + 1)]
    if not v1:
        out.append((BLE_PATCH, BLE_PATCH + 2))
    return out


def audit_patch(stock, patched, v1=False):
    """改动范围审计: 返回 (通过, 差异区域列表)."""
    allowed = _regions(v1)
    diffs = []
    i, n = 0, len(stock)
    while i < n:
        if stock[i] != patched[i]:
            j = i
            while j < n and stock[j] != patched[j]:
                j += 1
            diffs.append((i, j))
            i = j
        else:
            i += 1
    merged = []
    for a, b in diffs:
        if merged and a - merged[-1][1] < 16:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    ok = all(any(l <= a and b <= r for l, r in allowed) for a, b in merged)
    return ok, merged


def to_encrypted(plain):
    return ninebot_tea.encrypt(plain)


def from_encrypted(enc):
    return ninebot_tea.decrypt(enc)
