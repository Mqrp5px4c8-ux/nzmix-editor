"""Unicorn 仿真台 v2: 从 0x7648 阈值检查入口直接进入, 验证引擎行为.

入口约定 (文档化, 供仿真器/编辑器调用):
  r0 = 速度(s16 符号扩展, 例如 3.00 -> 0x0C00)
  r1 = 速度指针 (原厂: r4+0x56, v2 需保持一致)
  r2 = 模式指针 (原厂: r4+0x38, v2 需保持一致)
  r3 = LED 基址 (0x200012B4)
  r4 = 状态基址 (0x20000FB9)
  r5 = 停车阈值 (原始速度单位, 默认 1345 -> 0x0549)
  r6 = 8000 (硬编码常量)
  LR = 0x8007648 + 2 (bl 0x764A 的返回地址)

引擎出口:
  返回地址为 0x80075DC (原厂暗尾, 它自己会置 r0=0, r1=r4+0x56 并汇入 0x7772).
"""
import pathlib
import struct
import sys

import unicorn as U
from unicorn import (UC_ARCH_ARM, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_MEM_READ,
                     UC_HOOK_MEM_UNMAPPED, UC_HOOK_MEM_WRITE, UC_MODE_MCLASS, UC_MODE_THUMB, Uc)
from unicorn import arm_const as A

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E

FLASH = 0x08000000
RAM = 0x20000000
LED = 0x200012B4
STATE = 0x20000FB9

NAMES = {
    "stock": "NZMIX_DIS_v314_stock.plain.bin",
    "purple": "NZMIX_DIS_ThirdParty_PurpleStrobe.plain.bin",
    "ng02": "NZMIX_DIS_v314_ng02_rainbow_park_blue.bin",
}

def load_plain(name):
    plain_path = pathlib.Path("work/plaintext") / NAMES.get(name, name)
    if plain_path.exists():
        return plain_path.read_bytes()
    # 加密固件
    enc_path = pathlib.Path("work") / NAMES.get(name, name)
    if enc_path.exists():
        import nzmix_v2
        plain = nzmix_v2.from_encrypted(enc_path.read_bytes())
        return plain
    raise FileNotFoundError(f"未找到固件: {name}")

def load_plain(name):
    plain_path = pathlib.Path("work/plaintext") / NAMES.get(name, name)
    if plain_path.exists():
        return plain_path.read_bytes()
    # 加密固件
    enc_path = pathlib.Path("work") / NAMES.get(name, name)
    if enc_path.exists():
        import nzmix_v2
        plain = nzmix_v2.from_encrypted(enc_path.read_bytes())
        return plain
    raise FileNotFoundError(f"未找到固件: {name}")

def make_uc(plain, cpu=A.UC_CPU_ARM_CORTEX_M3):
    uc = Uc(UC_ARCH_ARM, UC_MODE_MCLASS | UC_MODE_THUMB)
    uc.ctl_set_cpu_model(cpu)
    uc.mem_map(FLASH, 0x20000)
    uc.mem_write(FLASH, plain.ljust(0x20000, b"\0"))
    uc.mem_map(RAM, 0x8000)
    uc.mem_map(0x40000000, 0x10000000)
    uc.mem_map(0xE0000000, 0x100000)
    st = {"returned": False, "icount": 0, "trace": [], "led_w": [], "led_r": [], "unmapped": None,
          "intr": None, "at7772": [], "at7652": [], "eng_writes": []}
    uc._st = st

    def on_stop(uc_, addr, size, ud):
        st["returned"] = True
        uc_.emu_stop()

    def on_code(uc_, addr, size, ud):
        st["icount"] += 1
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
        # 允许未映射区域访问，返回 0
        return True

    def on_intr(uc_, intno, ud):
        # 忽略 PendSV (intno=3) 和 SysTick，不停止仿真
        if intno == 3 or intno == 4:
            return
        st["intr"] = (intno, uc_.reg_read(A.UC_ARM_REG_PC))
        uc_.emu_stop()

    def on_led_w(uc_, access, address, size, value, ud):
        pc = uc_.reg_read(A.UC_ARM_REG_PC)
        rec = (pc, address - LED, size, value)
        st["led_w"].append(rec)
        if 0x8007652 <= pc < 0x8007758:
            st["eng_writes"].append(rec)

    def on_led_r(uc_, access, address, size, value, ud):
        st["led_r"].append((uc_.reg_read(A.UC_ARM_REG_PC), address - LED, size))

    uc.hook_add(UC_HOOK_CODE, on_stop, begin=0x0801F000, end=0x0801F000)
    uc.hook_add(UC_HOOK_CODE, on_code, begin=0x8007652, end=0x8007758)
    uc.hook_add(UC_HOOK_CODE, on_code, begin=0x8007772, end=0x8007772)
    uc.hook_add(UC_HOOK_MEM_UNMAPPED, on_unmapped)
    uc.hook_add(UC_HOOK_INTR, on_intr)
    uc.hook_add(UC_HOOK_MEM_WRITE, on_led_w, begin=LED, end=LED + 0xF)
    uc.hook_add(UC_HOOK_MEM_READ, on_led_r, begin=LED, end=LED + 0xF)
    return uc

def run_from_threshold(uc, speed_s16, threshold=1345):
    """从 0x7648 阈值检查入口运行到返回."""
    uc.reg_write(A.UC_ARM_REG_R0, speed_s16)
    uc.reg_write(A.UC_ARM_REG_R1, STATE + 0x56)  # r4+0x56
    uc.reg_write(A.UC_ARM_REG_R2, STATE + 0x38)  # r4+0x38
    uc.reg_write(A.UC_ARM_REG_R3, LED)
    uc.reg_write(A.UC_ARM_REG_R4, STATE)
    uc.reg_write(A.UC_ARM_REG_R5, threshold)
    uc.reg_write(A.UC_ARM_REG_R6, 0x1F40)  # 8000
    uc.reg_write(A.UC_ARM_REG_LR, 0x8007648 | 1)  # 从 0x7648 进入
    uc.reg_write(A.UC_ARM_REG_SP, 0x20003F00)
    try:
        uc.emu_start(0x8007648 | 1, 0, count=1000000)
    except U.unicorn.UcError as e:
        return f"UcError: {e} pc={uc.reg_read(A.UC_ARM_REG_PC):#x}"
    if uc._st["unmapped"]:
        return f"UNMAPPED access={uc._st['unmapped'][0]} addr={uc._st['unmapped'][1]:#x} pc={uc._st['unmapped'][3]:#x}"
    if uc._st["intr"]:
        return f"INTR {uc._st['intr']}"
    if not uc._st["returned"]:
        return f"TIMEOUT/limit icount={uc._st['icount']} pc={uc.reg_read(A.UC_ARM_REG_PC):#x}"
    return None

def led_values(uc):
    return bytes(uc.mem_read(LED, 0x10))

if __name__ == "__main__":
    import sys
    name = sys.argv[1] if len(sys.argv) > 1 else "ng02"
    plain = load_plain(name)
    uc = make_uc(plain)

    # 测试几种速度/效果组合
    tests = [
        (0x0C00, "3.00, 常亮(绿->蓝)"),
        (0x0C00, "3.00, 彩虹(红->绿)"),
        (0x0549, "1345, 停车"),
        (0x0400, "4.00, 爆闪"),
    ]

    for speed, desc in tests:
        print(f"\n测试: {desc} (速度={speed:#x})")
        err = run_from_threshold(uc, speed)
        if err:
            print(f"  错误: {err}")
            continue
        st = uc._st
        print(f"  icount={st['icount']}, 引擎入口={len(st['at7652'])}, 7772={len(st['at7772'])}")
        if st['at7652']:
            r, sp, lr = st['at7652'][0]
            print(f"  入口寄存器: r0={r[0]:#x} r1={r[1]:#x} r2={r[2]:#x} r3={r[3]:#x} r5={r[5]:#x}")
        if st['at7772']:
            regs, sp2 = st['at7772'][0]
            print(f"  7772 寄存器: r0={regs[0]:#x} r1={regs[1]:#x} r2={regs[2]:#x} r3={regs[3]:#x}")
        print(f"  LED 值: {led_values(uc).hex(' ')}")
        print(f"  引擎写入: {len(st['eng_writes'])} 条")
