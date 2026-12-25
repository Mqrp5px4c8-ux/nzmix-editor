"""计算 v2 区域布局."""
import json

meta = json.load(open("work/engine_v2.json", encoding="utf-8"))
print("region_start:", hex(meta["region_start"]))
print("region_end:", hex(meta["region_end"]))
print("drive_addr:", hex(meta["drive_addr"]))
print("park_addr:", hex(meta["park_addr"]))
print("code_len:", meta["code_len"])
print("total:", hex(meta["region_start"] + meta["code_len"] + 24))
print("tail0:", hex(meta["park_addr"] + 8))
print("region_end - tail0:", meta["region_end"] - (meta["park_addr"] + 8))
