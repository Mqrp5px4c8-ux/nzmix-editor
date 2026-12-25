"""keystone 语义探测: adr 立即数含义 / 绝对地址 b / 窄编码检查."""
from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB
import capstone

ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)


def t(src, addr):
    try:
        enc, n = ks.asm(src, addr=addr)
        b = bytes(enc)
        ins = list(md.disasm(b, addr))
        txt = "; ".join(f"{i.mnemonic} {i.op_str}" for i in ins)
        print(f"  {src!r:34s} @{addr:#x} -> {b.hex(' '):<16s} [{len(b)}B]  {txt}")
        return b
    except Exception as e:
        print(f"  {src!r:34s} @{addr:#x} -> ERROR {e}")
        return None


print("== adr 语义 ==")
t("adr r6, #16", 0x08007654)
t("adr r6, #20", 0x08007654)
t("adr r6, .Lcfg; .Lcfg: .word 0", 0x08007654)
t("adr r6, .Lcfg; nop; nop; nop; .align 2; .Lcfg: .word 0", 0x08007654)
print("== 绝对地址 b ==")
t("b #0x080075dc", 0x08007700)
t("b #0x08007710", 0x08007700)
t("b 0x080075dc", 0x08007700)
print("== 窄编码检查 ==")
for s in ["lsls r2, r2, r1", "lsrs r0, r0, r1", "ands r0, r2", "muls r1, r2", "subs r2, r0",
          "adds r0, r3", "adds r2, r1", "mov r1, r2", "bhs #0x08007710", "blo #0x08007710",
          "push {r1-r7, lr}", "pop {r1-r7, lr}", "cmp r0, r5", "bgt #0x08007710",
          "ldrb r7, [r6]", "ldrb r1, [r6, #1]", "strb r0, [r3, #0xf]", "ldr r5, [pc, #0]"]:
    t(s, 0x08007654)
t("bl #0x08007720", 0x08007690)
t("bl nzmix_v2_tri; nop", 0x08007690)
