"""连跑 N tick, 观察状态机推进与引擎进入情况 (stock)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E
import emu_trace as T

plain = E.load_plain("stock")
uc = E.make_uc(plain, trace=True)
uc.mem_write(E.STATE + 0x38, b"\x08")
uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))
uc.mem_write(0x20000C20, (3000).to_bytes(2, "little"))
uc.mem_write(0x2000101B, b"\x01")

for t in range(1, 61):
    err = E.run_tick(uc)
    st = uc._st
    eng = len(st["at7652"])
    mark = ""
    if err:
        mark = f"  !! {err}"
    if eng or t <= 6 or t % 10 == 0 or mark:
        r = st["at7652"][0][0] if eng else None
        print(f"tick{t:3d}: icount={st['icount']:5d} engine={eng} "
              f"LED={[hex(v) for v in uc.mem_read(E.LED + 9, 7)]}{mark}"
              + (f"  入口r0={r[0]:#x} r5={r[5]:#x} r4={r[3]:#x}" if eng else ""))
    if mark:
        break
