"""修复版控制流扫描：b<cc> 用 0xF000 掩码（含 cond>=8）."""
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()
IMG_END = BASE + len(data)

KEY = {
    0x080075b8: "速度分区入口",
    0x08007652: "画布",
    0x08007648: "中速检查",
    0x08007686: "低速区",
    0x080075dc: "暗尾",
    0x080075d8: "B尾",
    0x08007772: "公共延续",
    0x08007774: "延续后",
    0x080074ee: "tail0x56",
    0x080074f6: "0x1717检查",
}


def scan_branches(start, end):
    out = []
    for addr in range(start, end - 1, 2):
        hw = int.from_bytes(data[addr - BASE:addr - BASE + 2], "little")
        if (hw & 0xF000) == 0xD000 and (hw & 0xF000) != 0xD000 + (0xE << 12):
            pass
        if (hw & 0xF000) == 0xD000:  # b<cc>
            cond = (hw >> 8) & 0xF
            if cond == 0xE:
                continue  # 0xDE = 永久undefined, 0xDF=svc
            imm = hw & 0xFF
            if imm >= 128:
                imm -= 256
            tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
            out.append((addr, f"bcc{cond}", tgt))
        elif (hw & 0xF800) == 0xE000:  # b
            imm = hw & 0x7FF
            if imm >= 0x400:
                imm -= 0x800
            tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
            out.append((addr, "b", tgt))
        elif (hw & 0xF800) == 0xF000:  # bl
            hw2 = int.from_bytes(data[addr - BASE + 2:addr - BASE + 4], "little")
            if (hw2 & 0xD000) == 0xD000:
                off = ((hw & 0x7FF) << 12) | (hw2 & 0x7FF)
                if off & 0x400000:
                    off -= 0x800000
                tgt = (addr + 4 + off * 2) & 0xFFFFFFFF
                out.append((addr, "bl", tgt))
    return out


allbrs = scan_branches(BASE, IMG_END)
print(f"全镜像分支总数: {len(allbrs)}")
incoming = defaultdict(list)
for addr, kind, tgt in allbrs:
    incoming[tgt].append((addr, kind))

for k, name in KEY.items():
    hits = incoming.get(k, [])
    print(f"{name} ({k:#x}): {len(hits)} <- {[f'{a & 0xFFFFFF:x}({t})' for a, t in hits[:10]]}")
