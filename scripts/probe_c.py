"""确认原地引擎区 [0x7652,0x7758) 无指针字面量/adr/间接引用; 列出调度函数的外部调用."""
import pathlib
import struct

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()
LO, HI = 0x08007652, 0x08007758

print("== 指向 [0x7652,0x7758) 的 32 位字面量(含 thumb 位) ==")
n = 0
for off in range(0, len(data) - 3):
    v = struct.unpack_from("<I", data, off)[0]
    if LO <= (v & ~1) < HI:
        n += 1
        print(f"   @{BASE + off:#x} = {v:#010x}")
print("   合计:", n)

print("== adr 指向该区 ==")
n = 0
for off in range(0, len(data) - 1, 2):
    a = BASE + off
    h = int.from_bytes(data[off:off + 2], "little")
    if (h & 0xF800) == 0xA000:
        t = ((a + 4) & ~3) + (h & 0xFF) * 4
        if LO <= t < HI:
            n += 1
            print(f"   adr @{a:#x} -> {t:#x}")
print("   合计:", n)

print("== ldr 字面量 读取落在该区(把该区当数据池读) ==")
n = 0
for off in range(0, len(data) - 1, 2):
    a = BASE + off
    h = int.from_bytes(data[off:off + 2], "little")
    if (h & 0xF800) == 0x4800:
        t = ((a + 4) & ~3) + (h & 0xFF) * 4
        if LO <= t < HI:
            n += 1
            print(f"   ldr r{(h >> 8) & 7} @{a:#x} -> {t:#x}")
print("   合计:", n, "(函数自身池内引用预期为 0: 原厂池在 0x75f0-0x7646/0x7938+)")
