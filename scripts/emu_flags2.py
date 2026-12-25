"""自动发现使灯效路径可达的开关标志链: 迭代运行-追踪-补标志."""
import pathlib
import struct
import sys

import capstone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E
from unicorn import arm_const as A

md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
plain = E.load_plain("stock")
BASE = E.FLASH


def litval(addr_off, imm):
    lit = ((BASE + addr_off + 4) & ~3) + imm
    return lit, struct.unpack_from("<I", plain, lit - BASE)[0]


uc = E.make_uc(plain, trace=True)
# 初始输入 + 已知上电标志
for off, val in [(0x18, 1), (1, 1), (0x3e, 1)]:
    uc.mem_write(0x20000FB9 + off, bytes([val]))
uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))
uc.mem_write(0x2000101B, b"\x01")

for it in range(12):
    for off, val in set(uc.mem_read(0x20000FB9, 0x60)) and [] or []:
        pass
    err = E.run_tick(uc)
    st = uc._st
    reached = len(st["at7652"]) > 0
    print(f"[{it}] err={err} engine={reached} icount={st['icount']}")
    if reached or err:
        break
    # 找轨迹里最后一段: ldr rX,[pc] -> ldrb -> cmp #1 -> bne/未达标 → 设为 1
    tr = st["trace"]
    # 从轨迹尾部往前找 cmp #1 之前最近的 ldr literal
    hit = None
    for i in range(len(tr) - 1, 1, -1):
        code = plain[tr[i] - BASE:tr[i] - BASE + 2]
        ins = next(md.disasm(code, tr[i]), None)
        if ins and ins.mnemonic == "cmp" and ins.op_str.endswith("#1"):
            for j in range(i - 1, i - 6, -1):
                code2 = plain[tr[j] - BASE:tr[j] - BASE + 2]
                ins2 = next(md.disasm(code2, tr[j]), None)
                if ins2 and ins2.mnemonic == "ldr" and "[pc" in ins2.op_str:
                    imm = int(ins2.op_str.split("#")[1].rstrip("]"), 0)
                    lit, val = litval(tr[j] - BASE, imm)
                    hit = (lit, val, tr[i])
                    break
            if hit:
                break
    if not hit:
        print("  未找到模式, 手工处理; 尾部轨迹:", [hex(a) for a in tr[-10:]])
        break
    lit, val, cmpaddr = hit
    # 指针目标地址 = 字面量值
    print(f"  开关字面量 @ {lit:#07x} = {val:#010x} (cmp@{cmpaddr:#x}) → 把[{val:#010x}]=1")
    uc.mem_write(val, b"\x01")

err = E.run_tick(uc)
st = uc._st
print("最终:", err, "engine hits:", len(st["at7652"]), "icount:", st["icount"])
if st["at7652"]:
    r, sp, lr = st["at7652"][0]
    names = ["r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7"]
    print("  引擎入口寄存器:", {n: hex(v) for n, v in zip(names, r)}, "SP:", hex(sp), "LR:", hex(lr))
