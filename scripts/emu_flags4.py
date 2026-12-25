"""设电机速度后追踪骑行灯效路径是否可达 0x7652."""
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
uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))     # 车速
uc.mem_write(0x20000C20, (3000).to_bytes(2, "little"))    # 电机速度(>1345)
uc.mem_write(0x2000101B, b"\x01")

err = E.run_tick(uc)
st = uc._st
print("err:", err, "icount:", st["icount"], "engine:", len(st["at7652"]), "7772:", len(st["at7772"]))
tr = st["trace"]
print("尾部:", [hex(a) for a in tr[-16:]])
if st["at7652"]:
    r, sp, lr = st["at7652"][0]
    names = ["r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7"]
    print("引擎入口:", {n: hex(v) for n, v in zip(names, r)}, "SP:", hex(sp), "LR:", hex(lr))
if st["at7772"]:
    print("0x7772 时寄存器:", [hex(v) for v in st["at7772"][0][0]], "SP:", hex(st["at7772"][0][1]))
print("LED 写:", [(hex(p), o, hex(v)) for p, o, _, v in st["led_w"]][:20])
print("\n".join(T.annotated_trace(uc, plain, upto=0x08007652, show_from=0x08007C3A)))
