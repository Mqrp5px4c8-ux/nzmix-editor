"""抓出每 tick 内写 [0x20001067] 的 PC 序列."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E
from unicorn import UC_HOOK_MEM_WRITE
from unicorn import arm_const as A

FLAG = 0x20001067
plain = E.load_plain("stock")
uc = E.make_uc(plain, trace=True)
for off, val in [(0x18, 1), (1, 1), (0x3e, 1)]:
    uc.mem_write(E.STATE + off, bytes([val]))
uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))
uc.mem_write(0x2000101B, b"\x01")

hits = []


def on_flag_w(uc_, access, address, size, value, ud):
    hits.append((uc_.reg_read(A.UC_ARM_REG_PC), value))


uc.hook_add(UC_HOOK_MEM_WRITE, on_flag_w, begin=FLAG, end=FLAG)
err = E.run_tick(uc)
print("err:", err, "icount:", uc._st["icount"])
print("写 [0x20001067] 的序列:", [(hex(pc), hex(v)) for pc, v in hits])
