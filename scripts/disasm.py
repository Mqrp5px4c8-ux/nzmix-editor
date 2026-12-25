"""NZMIX 明文固件反汇编工具.

按 ARM 基址 0x08000000 链接，Thumb-1 混合数据反汇编。
"""
import pathlib
import sys

import capstone

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000

_md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
_md.skipdata = True


def load(addr_start=None):
    data = PLAIN.read_bytes()
    if addr_start is None:
        return data, BASE
    return data, addr_start


def disasm_range(start, end, label=""):
    """反汇编 [start, end) 绝对地址区间，每行带地址."""
    data = PLAIN.read_bytes()
    off0 = start - BASE
    code = data[off0:end - BASE]
    print(f"---- {label} [{start:#07x} - {end:#07x}] ----")
    for insn in _md.disasm(code, start):
        print(f"  {insn.address:#07x}: {insn.bytes.hex(' '):<12s} {insn.mnemonic}\t{insn.op_str}")


def find_branch_targets(start, end):
    """粗扫 [start,end) 内的所有 b/b<cc>/bl 目标（用于引用分析）."""
    targets = set()
    data = PLAIN.read_bytes()
    for addr in range(start, end, 2):
        hw = int.from_bytes(data[addr - BASE:addr - BASE + 2], "little")
        if (hw & 0xF800) == 0xE000:  # b
            imm = hw & 0x7FF
            if imm >= 0x400:
                imm -= 0x800
            targets.add((addr + 4 + imm * 2) & MASK32)
        elif (hw & 0xF000) == 0xD000 and (hw & 0xF000) != 0xE000:  # b<cc>
            imm = hw & 0xFF
            if imm >= 128:
                imm -= 256
            targets.add((addr + 4 + imm * 2) & MASK32)
    return targets


MASK32 = 0xFFFFFFFF

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "vector"
    if which == "vector":
        disasm_range(0x08000000, 0x08000060, "向量表+头部")
    elif which == "func6900":
        disasm_range(0x08006900, 0x080069C0, "0x6900 调度函数头部")
    elif which == "zone":
        disasm_range(0x080075a0, 0x08007690, "速度分区配色 0x75a0-0x7690")
    elif which == "zone2":
        disasm_range(0x08007690, 0x08007950, "停车区+公共延续 0x7690-0x7950")
    elif which == "mid":
        disasm_range(0x08007400, 0x080075a0, "灯光命令分发 0x7400-0x75a0")
    elif which == "tail":
        disasm_range(0x080075d0, 0x080075f0, "出口尾巴 0x75d0-0x75f0")
    elif which == "anim":
        disasm_range(0x080078a0, 0x08007940, "原厂分档动画 0x78a0-0x7940")
