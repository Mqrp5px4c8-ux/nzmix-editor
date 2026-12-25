"""大范围反汇编工具: dump <start_hex> <end_hex> [label]."""
import pathlib
import sys

import capstone

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAIN = ROOT / "work" / "plaintext" / "NZMIX_DIS_v314_stock.plain.bin"
BASE = 0x08000000
data = PLAIN.read_bytes()

md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
md.skipdata = True

start = int(sys.argv[1], 16)
end = int(sys.argv[2], 16)
label = sys.argv[3] if len(sys.argv) > 3 else ""
code = data[start - BASE:end - BASE]
print(f"---- {label} [{start:#07x} - {end:#07x}] ----")
for insn in md.disasm(code, start):
    print(f"  {insn.address:#07x}: {insn.bytes.hex(' '):<12s} {insn.mnemonic}\t{insn.op_str}")
