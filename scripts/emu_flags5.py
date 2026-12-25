"""设骑行状态标志, 验证灯效路径可达 0x7652 引擎入口 (stock)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E
import emu_trace as T

plain = E.load_plain("stock")
uc = E.make_uc(plain, trace=True)
uc.mem_write(E.STATE + 0x38, b"\x08")                    # bit3 = 骑行
uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))    # 车速 3.00
uc.mem_write(0x20000C20, (3000).to_bytes(2, "little"))
uc.mem_write(0x2000101B, b"\x01")

err = E.run_tick(uc)
st = uc._st
print("err:", err, "icount:", st["icount"], "engine(0x7652):", len(st["at7652"]),
      "7772:", len(st["at7772"]))
if st["at7652"]:
    r, sp, lr = st["at7652"][0]
    names = ["r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7"]
    print("引擎入口寄存器:", {n: hex(v) for n, v in zip(names, r)}, "SP:", hex(sp), "LR:", hex(lr))
if st["at7772"]:
    print("0x7772:", [hex(v) for v in st["at7772"][0][0]], "SP:", hex(st["at7772"][0][1]))
print("LED 写入:", [(hex(p), o, hex(v)) for p, o, _, v in st["led_w"]][:24])
print("LED 终值:", bytes(uc.mem_read(E.LED, 0x10)).hex(" "))
tr = st["trace"]
# 打印进入引擎前后的关键轨迹段
seg = [a for a in tr]
try:
    i = seg.index(0x08007652)
    print("引擎入口轨迹位置:", i, "/", len(seg))
    print("\n".join(T.annotated_trace(uc, plain, upto=0x08007772, show_from=0x08007640)))
except ValueError:
    print("未进入引擎; 轨迹尾部:", [hex(a) for a in tr[-20:]])
