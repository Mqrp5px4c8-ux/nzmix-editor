"""修正 bl 解码（含 J1/J2/I1/I2）后重新验证注入区安全性."""
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()

REGIONS = {
    "引擎区": (0x18DA4, 0x18E9E),
    "彩虹区": (0x18FB0, 0x19003),
}


def bl_target(addr, hw1, hw2):
    s = (hw1 >> 10) & 1
    i1 = 1 - (((hw2 >> 13) & 1) ^ s)
    i2 = 1 - (((hw2 >> 11) & 1) ^ s)
    imm10h = hw1 & 0x3FF
    imm10l = hw2 & 0x3FF
    off = (s << 23) | (i1 << 22) | (i2 << 21) | (imm10h << 11) | (imm10l << 1)
    if s:
        off -= 1 << 24
    return (addr + 4 + off) & 0xFFFFFFFF


incoming = defaultdict(list)
for addr in range(BASE, BASE + len(data) - 3, 2):
    hw = int.from_bytes(data[addr - BASE:addr - BASE + 2], "little")
    tgt = None
    kind = None
    if (hw & 0xF000) == 0xD000:
        cond = (hw >> 8) & 0xF
        if cond >= 0xE:
            continue
        imm = hw & 0xFF
        if imm >= 128:
            imm -= 256
        tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
        kind = f"bcc{cond}"
    elif (hw & 0xF800) == 0xE000:
        imm = hw & 0x7FF
        if imm >= 0x400:
            imm -= 0x800
        tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
        kind = "b"
    elif (hw & 0xF800) == 0xF000:
        hw2 = int.from_bytes(data[addr - BASE + 2:addr - BASE + 4], "little")
        if (hw2 & 0xD000) == 0xD000:
            tgt = bl_target(addr, hw, hw2)
            kind = "bl"
    if tgt is None:
        continue
    for name, (s, e) in REGIONS.items():
        if s <= tgt - BASE < e:
            incoming[name].append((addr, kind, tgt))

for name in REGIONS:
    hits = incoming.get(name, [])
    print(f"{name}: 分支进入 {len(hits)} 处", [f"{a & 0xFFFFFF:x}({k}->{t & 0xFFFFFF:x})" for a, k, t in hits[:8]])
