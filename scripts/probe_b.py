"""综合调查: 调用者 / 字面量引用 / 完整入边扫描 / 关键函数反汇编."""
import pathlib
import struct
import sys
from collections import defaultdict

import capstone

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()
END = BASE + len(data)

md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
md.skipdata = True


def hw(at):
    return int.from_bytes(data[at - BASE:at - BASE + 2], "little")


def disasm(start, end, label=""):
    print(f"---- {label} [{start:#07x} - {end:#07x}] ----")
    for insn in md.disasm(data[start - BASE:end - BASE], start):
        extra = ""
        # 解析 ldr rX,[pc,#imm] 的字面量
        if insn.mnemonic == "ldr" and "[pc" in insn.op_str:
            try:
                imm = int(insn.op_str.split("#")[1].rstrip("]"), 0)
                lit = ((insn.address + 4) & ~3) + imm
                val = struct.unpack_from("<I", data, lit - BASE)[0]
                extra = f"   ; [{lit:#07x}] = {val:#010x}"
            except Exception:
                pass
        if insn.mnemonic in ("b", "bl") or insn.mnemonic.startswith("b.") or (
                insn.mnemonic.startswith("b") and len(insn.mnemonic) <= 3):
            try:
                tgt = int(insn.op_str.lstrip("#"), 16)
                extra += f"   ; -> {tgt:#07x}"
            except Exception:
                pass
        print(f"  {insn.address:#07x}: {insn.bytes.hex(' '):<12s} {insn.mnemonic:<8s} {insn.op_str}{extra}")
    print()


def all_branches():
    out = []
    for off in range(0, len(data) - 3, 2):
        addr = BASE + off
        h1 = hw(addr)
        if (h1 & 0xF000) == 0xD000 and ((h1 >> 8) & 0xF) < 0xE:
            imm = h1 & 0xFF
            if imm >= 128:
                imm -= 256
            out.append((addr, "bcc", (addr + 4 + imm * 2) & 0xFFFFFFFF))
        elif (h1 & 0xF800) == 0xE000:
            imm = h1 & 0x7FF
            if imm >= 0x400:
                imm -= 0x800
            out.append((addr, "b", (addr + 4 + imm * 2) & 0xFFFFFFFF))
        elif (h1 & 0xF800) == 0xF000:
            h2 = hw(addr + 2)
            if (h2 & 0xD000) == 0xD000:
                s = (h1 >> 10) & 1
                i1 = 1 - (((h2 >> 13) & 1) ^ s)
                i2 = 1 - (((h2 >> 11) & 1) ^ s)
                o = (s << 24) | (i1 << 23) | (i2 << 22) | ((h1 & 0x3FF) << 12) | ((h2 & 0x7FF) << 1)
                if s:
                    o -= 1 << 25
                out.append((addr, "bl", (addr + 4 + o) & 0xFFFFFFFF))
    return out


BR = all_branches()

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "callers":
        for t in sys.argv[2:]:
            tgt = int(t, 16)
            hits = [(a, k) for a, k, tt in BR if tt == tgt]
            print(f"-> {tgt:#07x}: {len(hits)} 个调用/跳转: " + " ".join(f"{a:#x}({k})" for a, k in hits[:20]))
            # 字面量指针 (thumb 位)
            pat = struct.pack("<I", tgt | 1)
            ptrs = []
            i = data.find(pat)
            while i != -1:
                ptrs.append(BASE + i)
                i = data.find(pat, i + 1)
            print(f"   指针字面量 {tgt | 1:#010x}: {[hex(p) for p in ptrs]}")
    elif cmd == "litref":
        tgt = int(sys.argv[2], 16)
        print(f"== 引用字面量地址 {tgt:#07x} 的 ldr 指令 ==")
        for off in range(0, len(data) - 1, 2):
            a = BASE + off
            h = hw(a)
            if (h & 0xF800) == 0x4800:
                if ((a + 4) & ~3) + (h & 0xFF) * 4 == tgt:
                    rt = (h >> 8) & 7
                    print(f"   ldr r{rt} @ {a:#07x}")
    elif cmd == "incoming":
        lo, hi = int(sys.argv[2], 16), int(sys.argv[3], 16)
        print(f"== 从 [{lo:#x},{hi:#x}) 外部进入该区间的分支 ==")
        n = 0
        for a, k, t in BR:
            if lo <= t < hi and not (lo <= a < hi):
                n += 1
                print(f"   {a:#07x}({k}) -> {t:#07x}")
        print("   合计:", n)
    elif cmd == "d":
        disasm(int(sys.argv[2], 16), int(sys.argv[3], 16), sys.argv[4] if len(sys.argv) > 4 else "")
    elif cmd == "adr":
        # 扫描所有 adr 并打印目标在指定范围的
        lo, hi = int(sys.argv[2], 16), int(sys.argv[3], 16)
        for off in range(0, len(data) - 1, 2):
            a = BASE + off
            h = hw(a)
            if (h & 0xF800) == 0xA000:
                t = ((a + 4) & ~3) + (h & 0xFF) * 4
                if lo <= t < hi:
                    print(f"   adr r{(h >> 8) & 7} @ {a:#07x} -> {t:#07x}")
