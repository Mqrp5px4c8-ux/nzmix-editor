"""搜索关键全局变量的全部字面量引用，定位 LED 输出消费端."""
import pathlib
import struct

import capstone

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()

md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
md.skipdata = True

TARGETS = {
    0x200012B4: "LED结构体",
    0x20000F9C: "速度",
    0x2000101B: "模式字节",
    0x200012D0: "tick计数",
    0x200012D5: "事件标志",
}


def find_literals(value):
    """找 32 位字面量出现位置."""
    pat = struct.pack("<I", value)
    offs = []
    i = data.find(pat)
    while i != -1:
        offs.append(BASE + i)
        i = data.find(pat, i + 1)
    return offs


def disasm_around(addr, before=0x10, after=0x30):
    start = addr - before
    code = data[start - BASE:addr - BASE + after]
    return list(md.disasm(code, start))


for val, name in TARGETS.items():
    locs = find_literals(val)
    print(f"== {name} ({val:#010x}): {len(locs)} 处字面量 ==")
    for loc in locs:
        print(f"  字面量位置 {loc:#07x}")
    print()
