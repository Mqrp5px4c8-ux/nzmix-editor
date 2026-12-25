"""三方对比：原厂 vs displayv4 vs 紫色爆闪，提取差异区域."""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = ROOT / "work" / "plaintext"

stock = (P / "NZMIX_DIS_v314_stock.plain.bin").read_bytes()
disp = (P / "NZMIX_DIS_v314_displayv4.plain.bin").read_bytes()
purple = (P / "NZMIX_DIS_ThirdParty_PurpleStrobe.plain.bin").read_bytes()

assert len(stock) == len(disp) == len(purple) == 102404


def diff_regions(a, b, min_gap=16):
    """返回差异区域列表 [(start, end, a_bytes, b_bytes)]，相邻差异按 min_gap 合并."""
    regions = []
    i = 0
    n = len(a)
    starts = None
    last_diff = None
    for i in range(n):
        if a[i] != b[i]:
            if starts is None:
                starts = i
            last_diff = i
        else:
            if starts is not None and i - last_diff > min_gap:
                regions.append((starts, last_diff + 1))
                starts = None
    if starts is not None:
        regions.append((starts, last_diff + 1))
    return regions


def hexdump(data, start, end):
    out = []
    for off in range(start, end, 16):
        row = data[off:off + 16]
        hx = " ".join(f"{b:02x}" for b in row)
        out.append(f"  {off:06x}: {hx}")
    return "\n".join(out)


print("=== 原厂 vs displayv4 ===")
for s, e in diff_regions(stock, disp):
    print(f"区域 {s:#07x}-{e:#07x} ({e - s}B)")
    print("  原厂  :", stock[s:e].hex(" "))
    print("  disp4 :", disp[s:e].hex(" "))

print()
print("=== 原厂 vs 紫色爆闪 ===")
for s, e in diff_regions(stock, purple):
    print(f"区域 {s:#07x}-{e:#07x} ({e - s}B)")
    print("  原厂  :", stock[s:e].hex(" "))
    print("  爆闪  :", purple[s:e].hex(" "))

# 保存差异块供后续使用
regions = diff_regions(stock, purple)
print()
print("差异区域数:", len(regions))
main_regions = [(s, e) for s, e in regions if e - s > 8]
print("主差异块(>8B):", [(hex(s), hex(e)) for s, e in main_regions])
