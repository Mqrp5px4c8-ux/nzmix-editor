"""设 [0x20001067]=1 后, 打印 0x7c12 起的轨迹与后续判断链."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E
import emu_trace as T

plain = E.load_plain("stock")
uc = E.make_uc(plain, trace=True)
for off, val in [(0x18, 1), (1, 1), (0x3e, 1)]:
    uc.mem_write(E.STATE + off, bytes([val]))
uc.mem_write(0x20001067, b"\x01")
uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))
uc.mem_write(0x2000101B, b"\x01")

err = E.run_tick(uc)
st = uc._st
print("err:", err, "icount:", st["icount"], "engine:", len(st["at7652"]), "7772:", len(st["at7772"]))
tr = st["trace"]
print("尾部:", [hex(a) for a in tr[-14:]])
print("\n".join(T.annotated_trace(uc, plain, upto=0x08007D14, show_from=0x08007C12)))
