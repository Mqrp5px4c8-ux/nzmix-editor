"""验证注入区：全零检查 + 全镜像引用扫描（指针字面量/分支进入）."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()

REGIONS = {
    "引擎区": (0x18DA4, 0x18E9E),   # 250B
    "彩虹区": (0x18FB0, 0x19003),   # 84B
    "备用区A": (0x18C0F, 0x18C70),  # 97B
}

for name, (s, e) in REGIONS.items():
    seg = data[s:e]
    nonzero = [i for i, b in enumerate(seg) if b != 0]
    print(f"{name} [{s:#07x}-{e:#07x}] {e - s}B: 非零字节 {len(nonzero)} 个", end="")
    if nonzero:
        print(f" 首个@{s + nonzero[0]:#07x} 值{seg[nonzero[0]]:#04x}")
    else:
        print(" (全零 ✓)")

# 全镜像指针字面量扫描：有没有 32 位指针落在注入区（含 0x08000000 基址）
import struct
print("\n== 指针引用扫描 ==")
for name, (s, e) in REGIONS.items():
    refs = []
    for off in range(0, len(data) - 3):
        v = struct.unpack_from("<I", data, off)[0]
        if s <= v - BASE < e or s <= v < e:
            refs.append((BASE + off, v))
    print(f"{name}: 指针/值引用 {len(refs)} 处", [f"{a:#07x}->{v:#010x}" for a, v in refs[:6]])

# 分支进入扫描
from collections import defaultdict
incoming = defaultdict(list)
for addr in range(BASE, BASE + len(data) - 1, 2):
    hw = int.from_bytes(data[addr - BASE:addr - BASE + 2], "little")
    tgt = None
    if (hw & 0xF000) == 0xD000:
        imm = hw & 0xFF
        if imm >= 128:
            imm -= 256
        tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
    elif (hw & 0xF800) == 0xE000:
        imm = hw & 0x7FF
        if imm >= 0x400:
            imm -= 0x800
        tgt = (addr + 4 + imm * 2) & 0xFFFFFFFF
    elif (hw & 0xF800) == 0xF000:
        hw2 = int.from_bytes(data[addr - BASE + 2:addr - BASE + 4], "little")
        if (hw2 & 0xD000) == 0xD000:
            off = ((hw & 0x7FF) << 12) | (hw2 & 0x7FF)
            if off & 0x400000:
                off -= 0x800000
            tgt = (addr + 4 + off * 2) & 0xFFFFFFFF
    if tgt is None:
        continue
    for name, (s, e) in REGIONS.items():
        if s <= tgt - BASE < e:
            incoming[name].append((addr, tgt))

print("\n== 分支进入扫描 ==")
for name in REGIONS:
    print(f"{name}: {len(incoming.get(name, []))} 处分支进入", [f"{a & 0xFFFFFF:x}" for a, _ in incoming.get(name, [])[:6]])

# 向量表检查
print("\n== 向量表头部 ==")
import struct
sp = struct.unpack_from("<I", data, 0)[0]
reset = struct.unpack_from("<I", data, 4)[0]
print(f"初始SP={sp:#010x} Reset={reset:#010x} (基址 0x08000000 ✓)" if 0x08000000 <= reset < BASE + len(data) else "异常")
