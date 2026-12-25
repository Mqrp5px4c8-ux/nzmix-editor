"""迭代寻找使灯效逻辑可达的状态标志组合."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import emu_sched as E
import emu_trace as T

plain = E.load_plain("stock")
uc = E.make_uc(plain, trace=True)

# 已知需要上电类标志; 逐步补齐
FLAGS = [(0x18, 1), (1, 1), (0x3e, 1)]
for off, val in FLAGS:
    uc.mem_write(E.STATE + off, bytes([val]))
uc.mem_write(0x20000F9C, (300).to_bytes(2, "little"))
uc.mem_write(0x2000101B, b"\x01")

err = E.run_tick(uc)
st = uc._st
print("err:", err, "icount:", st["icount"],
      "engine hits:", len(st["at7652"]), "7772:", len(st["at7772"]))
tr = st["trace"]
print("最后 12 个 PC:", [hex(a) for a in tr[-12:]])
print(T.__doc__ if False else "")
print("\n".join(T.annotated_trace(uc, plain, upto=0x08007C60, show_from=0x08007C0A)))
