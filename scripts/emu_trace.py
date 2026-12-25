"""执行轨迹注释器: 跑 1 tick, 把 PC 轨迹反汇编成可读清单, 定位把灯效逻辑关掉的条件."""
import pathlib
import sys

import capstone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E
from unicorn import arm_const as A

md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)


def annotated_trace(uc, plain, upto=None, show_from=None):
    out = []
    for a in uc._st["trace"]:
        if show_from is not None and a < show_from:
            continue
        code = plain[a - E.FLASH:a - E.FLASH + 4]
        ins = next(md.disasm(code, a), None)
        txt = f"{ins.mnemonic} {ins.op_str}" if ins else "?"
        extra = ""
        # 寄存器快照无法回溯, 只标注关键地址
        out.append(f"  {a:#09x}: {txt}")
        if upto is not None and a == upto:
            break
    return out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "stock"
    plain = E.load_plain(name)
    uc = E.make_uc(plain, trace=True)
    uc.mem_write(E.STATE + 0x18, b"\x01")
    uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))
    uc.mem_write(0x2000101B, b"\x01")
    err = E.run_tick(uc)
    print("tick:", err or "OK", "icount=", uc._st["icount"])
    lines = annotated_trace(uc, plain, upto=0x08007B0C)
    print("\n".join(lines))
