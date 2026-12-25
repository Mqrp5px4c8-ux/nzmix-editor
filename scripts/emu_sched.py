"""Unicorn 仿真台: 在 Cortex-M0 模型上逐 tick 运行灯效调度函数 0x6900.

用法:
  python emu_sched.py probe  <stock|purple>          # 跑 1 tick, 打印 PC 轨迹摘要
"""
import pathlib
import sys

import unicorn as U
from unicorn import (UC_ARCH_ARM, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_MEM_READ,
                     UC_HOOK_MEM_UNMAPPED, UC_HOOK_MEM_WRITE, UC_MODE_MCLASS, UC_MODE_THUMB, Uc)
from unicorn import arm_const as A

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = ROOT / "work" / "plaintext"

FLASH = 0x08000000
FLASH_SZ = 0x20000
RAM = 0x20000000
RAM_SZ = 0x8000
STOP = 0x0801F000
SP0 = 0x20003F00
SCHED = 0x08006900
ENGINE_LO, ENGINE_HI = 0x08007652, 0x08007758
LED = 0x200012B4
STATE = 0x20000FB9          # r4


NAMES = {
    "stock": "NZMIX_DIS_v314_stock.plain.bin",
    "purple": "NZMIX_DIS_ThirdParty_PurpleStrobe.plain.bin",
    "displayv4": "NZMIX_DIS_v314_displayv4.plain.bin",
}


def load_plain(name):
    return (P / NAMES.get(name, name)).read_bytes()


def make_uc(plain, cpu=A.UC_CPU_ARM_CORTEX_M0, trace=False):
    uc = Uc(UC_ARCH_ARM, UC_MODE_MCLASS | UC_MODE_THUMB)
    uc.ctl_set_cpu_model(cpu)
    uc.mem_map(FLASH, FLASH_SZ)
    uc.mem_write(FLASH, plain.ljust(FLASH_SZ, b"\0"))
    uc.mem_map(RAM, RAM_SZ)
    uc.mem_map(0x40000000, 0x10000000)     # 全部外设 (含 0x40000000/0x48000000 GPIO), 读 0
    uc.mem_map(0xE0000000, 0x100000)       # 系统控制
    # 0x1FFFF000 区不映射: 若被访问会由 unmapped 钩子报告
    st = {"returned": False, "icount": 0, "trace": [], "led_w": [], "led_r": [], "unmapped": None,
          "intr": None, "at7772": [], "at7652": [], "eng_writes": []}
    uc._st = st

    def on_stop(uc_, addr, size, ud):
        st["returned"] = True
        uc_.emu_stop()

    def on_code(uc_, addr, size, ud):
        st["icount"] += 1
        if trace:
            st["trace"].append(addr)
        if addr == 0x08007772:
            regs = [uc_.reg_read(r) for r in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2,
                                              A.UC_ARM_REG_R3, A.UC_ARM_REG_R4)]
            st["at7772"].append((regs, uc_.reg_read(A.UC_ARM_REG_SP)))
        if addr == 0x08007652:
            regs = [uc_.reg_read(r) for r in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2,
                                              A.UC_ARM_REG_R3, A.UC_ARM_REG_R4, A.UC_ARM_REG_R5,
                                              A.UC_ARM_REG_R6, A.UC_ARM_REG_R7)]
            st["at7652"].append((regs, uc_.reg_read(A.UC_ARM_REG_SP), uc_.reg_read(A.UC_ARM_REG_LR)))

    def on_unmapped(uc_, access, address, size, value, ud):
        st["unmapped"] = (access, address, size, uc_.reg_read(A.UC_ARM_REG_PC))
        uc_.emu_stop()
        return False

    def on_intr(uc_, intno, ud):
        st["intr"] = (intno, uc_.reg_read(A.UC_ARM_REG_PC))
        uc_.emu_stop()

    def on_led_w(uc_, access, address, size, value, ud):
        pc = uc_.reg_read(A.UC_ARM_REG_PC)
        rec = (pc, address - LED, size, value)
        st["led_w"].append(rec)
        if ENGINE_LO <= pc < ENGINE_HI:
            st["eng_writes"].append(rec)

    def on_led_r(uc_, access, address, size, value, ud):
        st["led_r"].append((uc_.reg_read(A.UC_ARM_REG_PC), address - LED, size))

    uc.hook_add(UC_HOOK_CODE, on_stop, begin=STOP, end=STOP)
    if trace:
        uc.hook_add(UC_HOOK_CODE, on_code, begin=FLASH, end=FLASH + FLASH_SZ - 1)
    else:
        uc.hook_add(UC_HOOK_CODE, on_code, begin=0x08007652, end=0x08007652)
        uc.hook_add(UC_HOOK_CODE, on_code, begin=0x08007772, end=0x08007772)
    uc.hook_add(UC_HOOK_MEM_UNMAPPED, on_unmapped)
    uc.hook_add(UC_HOOK_INTR, on_intr)
    uc.hook_add(UC_HOOK_MEM_WRITE, on_led_w, begin=LED, end=LED + 0xF)
    uc.hook_add(UC_HOOK_MEM_READ, on_led_r, begin=LED, end=LED + 0xF)
    return uc


def reset_state(st):
    st.update(returned=False, icount=0, trace=[], led_w=[], led_r=[], unmapped=None, intr=None,
              at7772=[], at7652=[], eng_writes=[])


def run_tick(uc, count=400000):
    reset_state(uc._st)
    uc.reg_write(A.UC_ARM_REG_SP, SP0)
    uc.reg_write(A.UC_ARM_REG_LR, STOP | 1)
    try:
        uc.emu_start(SCHED | 1, 0, count=count)
    except U.unicorn.UcError as e:
        return f"UcError: {e} pc={uc.reg_read(A.UC_ARM_REG_PC):#x}"
    if uc._st["unmapped"]:
        return f"UNMAPPED access={uc._st['unmapped'][0]} addr={uc._st['unmapped'][1]:#x} pc={uc._st['unmapped'][3]:#x}"
    if uc._st["intr"]:
        return f"INTR {uc._st['intr']}"
    if not uc._st["returned"]:
        return f"TIMEOUT/limit icount={uc._st['icount']} pc={uc.reg_read(A.UC_ARM_REG_PC):#x}"
    return None


def led(uc):
    return bytes(uc.mem_read(LED, 0x10))


if __name__ == "__main__":
    cmd = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else "stock"
    plain = load_plain(name)
    uc = make_uc(plain, trace=(cmd == "probe"))
    # 输入: 车辆上电标志 + 速度 + 模式字节
    uc.mem_write(STATE + 0x18, b"\x01")
    uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))
    uc.mem_write(0x2000101B, b"\x01")
    err = run_tick(uc)
    st = uc._st
    print("tick1:", err or "OK", "icount=", st["icount"], "SP=", hex(uc.reg_read(A.UC_ARM_REG_SP)),
          "engine hits=", len(st["at7652"]), "7772 hits=", len(st["at7772"]))
    print("  LED 写入:", [(hex(p), off, hex(v)) for p, off, sz, v in st["led_w"]][:40])
    if cmd == "probe":
        # 轨迹压缩成基本块序列
        tr = st["trace"]
        blocks = []
        for i, a in enumerate(tr):
            if i == 0 or i + 1 >= len(tr) or tr[i + 1] != a + 2 and tr[i + 1] != a + 4:
                pass
            if i == 0 or a != blocks[-1][1] if blocks else True:
                blocks.append([a, a + 2])
            else:
                blocks[-1][1] = a + 2
        print("  基本块:", " ".join(f"{a:#x}" for a, _ in blocks))
