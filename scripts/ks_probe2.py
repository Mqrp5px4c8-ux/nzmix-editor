"""keystone 窄编码拼写探测(第二轮) + 调度函数内 LR 写入扫描."""
import pathlib

import capstone
from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)

print("== 窄编码拼写 ==")
for s in ["add r2, r0", "sub r2, r0", "add r0, r3", "sub r0, r3", "add r2, r1", "sub r3, r0",
          "adds r6, #8", "subs r6, #8", "adds r0, #9", "adds r6, #3", "adds r6, #2",
          "rsbs r2, r0, #0", "mvns r2, r0", "mov r2, r0", "mov r0, r3", "lsls r2, r2, #4",
          "ands r2, r7", "cmp r0, r2", "mov r1, lr", "mov lr, r1", "str r1, [sp, #4]",
          "pop {r1-r7}", "push {r0-r7}", "push {r1-r7}", "ldr r0, [sp]",
          "strb r2, [r1, r0]", "mov r1, r3", "adds r1, #9", "ldr r6, [pc, #0]",
          "bl x1; nop; x1: bx lr", "b x2; nop; x2: nop", "bne x3; x3: nop"]:
    try:
        enc, n = ks.asm(s, addr=0x08007654)
        b = bytes(enc)
        ins = list(md.disasm(b, 0x08007654))
        txt = "; ".join(f"{i.mnemonic} {i.op_str}" for i in ins)
        flag = "OK " if all(i.size == 2 or i.mnemonic == "bl" for i in ins) else "宽!"
        print(f"  {flag} {s!r:28s} -> {b.hex(' '):<16s} {txt}")
    except Exception as e:
        print(f"  ERR {s!r:28s} -> {e}")

# LR 写入扫描: 调度函数范围 [0x6900, 0x7a80)
ROOT = pathlib.Path(__file__).resolve().parent.parent
data = (ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin").read_bytes()
BASE = 0x08000000
print("\n== 调度函数 [0x6900,0x7a80) 中涉及 lr 的指令 ==")
md.skipdata = True
for insn in md.disasm(data[0x6900:0x7A80], BASE + 0x6900):
    ops = insn.op_str.replace(" ", "")
    if "lr" in ops or "pc" in ops:
        # 过滤: b/bl/bxx/cmp 字面量池垃圾
        if insn.mnemonic in ("bl", "blx", "b", "bx", "push", "pop", "ldr") or insn.mnemonic.startswith("b.") or (
                len(insn.mnemonic) == 3 and insn.mnemonic[0] == "b"):
            if insn.mnemonic in ("push", "pop", "bx", "blx", "mov", "ldr"):
                print(f"  {insn.address:#07x}: {insn.mnemonic} {insn.op_str}")
