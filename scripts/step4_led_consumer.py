"""反汇编 LED 结构体各引用点周边，找输出消费端（读 [X+9..e] 的例程）."""
import pathlib
import sys

import capstone

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()

md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
md.skipdata = True


def dump(addr, before, after, label):
    start = addr - before
    code = data[start - BASE:addr - BASE + after]
    print(f"---- {label} ({start:#07x} - {addr - BASE + after + BASE:#07x}) ----")
    for insn in md.disasm(code, start):
        mark = " <<<" if insn.address == addr else ""
        print(f"  {insn.address:#07x}: {insn.bytes.hex(' '):<12s} {insn.mnemonic}\t{insn.op_str}{mark}")
    print()


# LED 字面量的其他引用点（排除灯效函数区 0x75a0-0x7950 内的）
for addr, label in [
    (0x8006ba8, "LED引用A"),
    (0x8006f28, "LED引用B"),
    (0x80072d0, "LED引用C"),
    (0x8007bf4, "LED引用D"),
    (0x8007e34, "LED引用E"),
]:
    dump(addr, 0x20, 0x80, label)
