"""全固件控制流扫描：找出所有 b/b<cc>/bl 指令及其目标，统计进入关键地址的分支."""
import pathlib
import struct

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()
IMG_END = BASE + len(data)

KEY = {
    0x080075b8: "速度分区入口",
    0x08007652: "画布(紫爆闪替换点)",
    0x08007648: "中速区检查",
    0x08007686: "低速区",
    0x080075dc: "暗尾",
    0x080075d8: "B通道尾",
    0x08007772: "公共延续strb",
    0x08007774: "延续后事件检查",
    0x080074ee: "tail store 0x56",
    0x080074f6: "0x20001717检查",
    0x08007524: "[r4+0x45]检查",
    0x080078a6: "20tick动画",
    0x080074ea: "G通道写",
    0x08007970: "0x7582的跳转目标",
}


def scan_branches(start, end):
    """扫描 [start,end) 的 b/b<cc>/bl，返回 [(addr, kind, target)]."""
    out = []
    for addr in range(start, end - 1, 2):
        hw = int.from_bytes(data[addr - BASE:addr - BASE + 2], "little")
        if (hw & 0xF800) == 0xD000:  # 条件分支 b<cc>
            imm = hw & 0xFF
            if imm >= 128:
                imm -= 256
            tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
            out.append((addr, "b" + "eqne cs cc mi pl vs vc hi ls ge lt gt le al"[((hw >> 8) & 0xF) * 2:((hw >> 8) & 0xF) * 2 + 2], tgt))
        elif (hw & 0xF800) == 0xE000:  # b 无条件
            imm = hw & 0x7FF
            if imm >= 0x400:
                imm -= 0x800
            tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
            out.append((addr, "b", tgt))
        elif (hw & 0xF800) == 0xF000:  # bl 前半
            hw2 = int.from_bytes(data[addr - BASE + 2:addr - BASE + 4], "little")
            if (hw2 & 0xD000) == 0xD000:
                off = ((hw & 0x7FF) << 12) | (hw2 & 0x7FF)
                if off & 0x400000:
                    off -= 0x800000
                tgt = (addr + 4 + off * 2) & 0xFFFFFFFF
                out.append((addr, "bl", tgt))
    return out


# 1) 灯效函数区内的所有分支
brs = scan_branches(0x08006900, 0x08007938)
print(f"灯效区分支总数: {len(brs)}")

# 2) 哪些分支指向关键地址
from collections import defaultdict
incoming = defaultdict(list)
for addr, kind, tgt in brs:
    incoming[tgt].append((addr, kind))

print("\n== 关键地址的进入分支（灯效区内） ==")
for k, name in KEY.items():
    hits = incoming.get(k, [])
    print(f"{name} ({k:#x}): {len(hits)} 个 <- {[f'{a:#x}({t})' for a, t in hits[:8]]}")

# 3) 全镜像范围找指向 0x75b8 / 0x7652 的分支（可能来自远处）
print("\n== 全镜像扫描指向关键地址的分支 ==")
allbrs = scan_branches(BASE, IMG_END)
for k in [0x080075b8, 0x08007652, 0x08007648]:
    hits = [(a, t) for a, kind, t in allbrs if t == k]
    print(f"{k:#x}: {[(f'{a:#x}', kind) for a, kind in hits[:12]]}")

# 4) 灯效区入口 0x6900 的调用者（全镜像 bl 扫描）
print("\n== 全镜像 bl 到 0x6900 的调用者 ==")
hits = [(a) for a, kind, t in allbrs if t == 0x08006900 and kind == "bl"]
print([f"{a:#x}" for a in hits])

# 5) 灯效区分支目标分布（落点直方图 top）
print("\n== 灯效区分支目标 top20 ==")
cnt = defaultdict(int)
for addr, kind, tgt in brs:
    cnt[tgt] += 1
for tgt, c in sorted(cnt.items(), key=lambda x: -x[1])[:20]:
    note = KEY.get(tgt, "")
    print(f"  {tgt:#07x}  ×{c}  {note}")
