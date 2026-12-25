"""注入区安全性深查: 尾部 hexdump / 邻居数据性质 / adr+movw 引用 / Thumb-2 存在性."""
import pathlib
import struct

import capstone

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()

md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
md.detail = True

print("镜像长度:", len(data), hex(len(data)), "结束地址:", hex(BASE + len(data)))

# 1) 非零/零游程图（从 0x18a00 到结尾）
print("\n== 0x18a00 之后的零游程(>=16B) ==")
i = 0x18A00
while i < len(data):
    if data[i] == 0:
        j = i
        while j < len(data) and data[j] == 0:
            j += 1
        if j - i >= 16:
            print(f"  零游程 {i:#07x}-{j:#07x} ({j - i}B)")
        i = j
    else:
        i += 1

# 2) hexdump 尾部
print("\n== hexdump 0x18c00-0x18da4 ==")
for off in range(0x18C00, 0x18DA4, 16):
    print(f"  {off:06x}: {data[off:off + 16].hex(' ')}")
print("\n== hexdump 0x18e9e-0x19004 ==")
for off in range(0x18E9E, len(data), 16):
    print(f"  {off:06x}: {data[off:off + 16].hex(' ')}")

# 3) 全镜像 Thumb-2 (32位非bl/blx) 指令统计 → 判断内核
print("\n== 全镜像 32 位指令统计（线性反汇编，粗略） ==")
from collections import Counter
wide = Counter()
for start in range(0, len(data) - 3, 2):
    hw1 = int.from_bytes(data[start:start + 2], "little")
    if (hw1 & 0xF800) in (0xE800, 0xF000, 0xF800):
        ins = next(md.disasm(data[start:start + 4], BASE + start), None)
        if ins is not None and ins.size == 4:
            wide[ins.mnemonic] += 1
for k, v in wide.most_common(25):
    print(f"  {k:12s} {v}")

# 4) adr / add rX,pc / movw+movt 引用尾部区域
REGIONS = [(0x18C0F, 0x18C70), (0x18DA4, 0x18E9E), (0x18FB0, 0x19004)]


def in_region(addr):
    return any(s + BASE <= addr < e + BASE for s, e in REGIONS)


print("\n== 指向注入区的 adr/add pc/movw 引用 ==")
hits = 0
for start in range(0, len(data) - 3, 2):
    addr = BASE + start
    if addr + 1020 < REGIONS[0][0] + BASE:
        continue
    hw1 = int.from_bytes(data[start:start + 2], "little")
    # ADR: 10100 Rd imm8  → pc(=addr+4 aligned) + imm8*4
    if (hw1 & 0xF800) == 0xA000:
        imm8 = hw1 & 0xFF
        tgt = ((addr + 4) & ~3) + imm8 * 4
        if in_region(tgt):
            hits += 1
            print(f"  adr @{addr:#x} -> {tgt:#x}")
    # MOVW T3: 11110 i 10 0100 imm3 Rd imm8  (需与下个半字配合)
    if (hw1 & 0xFBF0) == 0xF240:
        hw2 = int.from_bytes(data[start + 2:start + 4], "little")
        if (hw2 & 0xF800) == 0x0800:
            imm = ((hw1 >> 0) & 0xF) | (((hw1 >> 10) & 0x1) << 10) | (((hw1 >> 12) & 0x7) << 12) | ((hw2 >> 4) & 0xF) << 8
            if 0x18C0F <= imm < 0x19004:
                hits += 1
                print(f"  movw @{addr:#x} -> {imm:#x} (可能是低 16 位)")
print("  命中:", hits)
