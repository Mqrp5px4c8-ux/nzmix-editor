"""NZMIX v2 灯效引擎 — 原地 Thumb-1 引擎, keystone 两遍装配 + capstone 严格校验.

布局（全部在灯效调度函数内部的原厂代码区, 不触碰任何数据表）:
  0x7650  : 原厂 `ble 0x7686` -> nop   (引擎接管全部 <8000 的速度)
  0x7652  : 引擎入口 (原厂"画布", 第三方爆闪固件也是从这里接管)
  0x7652-0x7757: 引擎代码 + NG02 配置块
             原厂 0x7686-0x7757 是低速分区配色 + 加速绿色指示, 入口只有 0x7650/0x7658
             两处, 禁用后必然不可达; 0x7758-0x7771 (公共绿色指示块) 与 0x7772 之后保持原样.

寄存器约定 (进入 0x7652 时, 与原厂/第三方固件一致):
  r0=速度(s16 符号扩展) r1=速度指针 r2=模式指针 r3=LED 基址 r4=状态基址 r5=停车阈值 r6=8000
出口: pop 恢复 r0-r7 后跳回原厂暗尾 0x75dc (它自己会置 r0=0, r1=r4+0x56 并汇入 0x7772).
"""
import json
import pathlib

import capstone
from keystone import KS_ARCH_ARM, KS_MODE_THUMB, Ks

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)

REGION_START = 0x08007652
REGION_END = 0x08007758          # 不含; 0x7758 起是仍然活跃的原厂代码
REGION_SIZE = REGION_END - REGION_START   # 262
NOP_PATCH = 0x08007650           # 原厂 ble 0x7686
THRESHOLD_ADDR = 0x08007938      # 32 位字面量 (低 16 位有效)
BOOST_ADDR = 0x080140A7          # 第三方包附带补丁 (可选)
STOCK_DARK_TAIL = 0x080075DC
MAGIC = b"NG02"
VERSION = 2

# 配置块
HDR_SIZE = 8
PROFILE_SIZE = 8
CFG_SIZE = HDR_SIZE + 2 * PROFILE_SIZE

EFFECTS = {"strobe": 0, "solid": 1, "breath": 2, "rainbow": 3, "probe": 4, "off": 5}

ENGINE_SRC = """\
    cmp   r0, r5
    push  {r0-r7}
    adr   r6, #%(adr_off)d
    bgt   Ldrive
    b     Lhave
Ldrive:
    subs  r6, #8
Lhave:
    ldrb  r7, [r6]
    ldrb  r1, [r6, #1]
    ldrb  r0, [r2]
    cmp   r0, #1
    beq   Lmode_a
    cmp   r0, #0
    bne   Ldark
    adds  r6, #3
Lmode_a:
    adds  r6, #2
    ldrb  r0, [r3, #0xf]
    adds  r0, #1
    strb  r0, [r3, #0xf]
    cmp   r7, #1
    blo   Lstrobe
    beq   Lsolid
    cmp   r7, #2
    beq   Lbreath
    cmp   r7, #3
    beq   Lrainbow
    cmp   r7, #4
    beq   Lprobe
Ldark:
    movs  r2, #0
    b     Lscale
Lstrobe:
    movs  r2, #1
    lsls  r2, r2, r1
    ands  r0, r2
    bne   Ldark
Lsolid:
    movs  r2, #1
    lsls  r2, r2, #8
Lscale:
    movs  r5, #3
Lscale_loop:
    ldrb  r1, [r6]
    muls  r1, r2
    lsrs  r1, r1, #8
    strb  r1, [r3, #9]
    strb  r1, [r3, #0xc]
    adds  r6, #1
    adds  r3, #1
    subs  r5, #1
    bne   Lscale_loop
    subs  r3, #3
Ltail:
    pop   {r0-r7}
    b     #0x080075dc
Lbreath:
    lsrs  r0, r0, r1
    movs  r2, #0x1f
    ands  r0, r2
    bl    Ltri
    b     Lscale
Ltri:
    cmp   r0, #15
    bhi   Ltri_dn
    mov   r2, r0
    b     Ltri_mul
Ltri_dn:
    rsbs  r2, r0, #0
    adds  r2, #31
Ltri_mul:
    mov   r1, r2
    lsls  r2, r2, #4
    add   r2, r1
    bx    lr
Lrainbow:
    lsrs  r0, r0, r1
    movs  r7, #0x1f
    ands  r0, r7
    bl    Ltri
    strb  r2, [r3, #9]
    strb  r2, [r3, #0xc]
    adds  r0, #11
    ands  r0, r7
    bl    Ltri
    strb  r2, [r3, #0xa]
    strb  r2, [r3, #0xd]
    adds  r0, #10
    ands  r0, r7
    bl    Ltri
    strb  r2, [r3, #0xb]
    strb  r2, [r3, #0xe]
    b     Ltail
Lprobe:
    lsrs  r0, r0, r1
    movs  r2, #7
    ands  r0, r2
    movs  r2, #0
    strb  r2, [r3, #9]
    strb  r2, [r3, #0xa]
    strb  r2, [r3, #0xb]
    strb  r2, [r3, #0xc]
    strb  r2, [r3, #0xd]
    strb  r2, [r3, #0xe]
    cmp   r0, #6
    bhs   Ltail
    adds  r0, #9
    add   r0, r3
    movs  r2, #0xff
    strb  r2, [r0]
    b     Ltail
"""

_ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
_md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
_md.detail = True


def _assemble(src, addr):
    enc, _ = _ks.asm(src, addr=addr)
    return bytes(enc)


def build_engine():
    """两遍装配. 返回 dict(code, cfg_addr, drive_addr, park_addr, region_bytes, listing)."""
    # pass 1: adr 占位 -> 得到代码长度
    code1 = _assemble(ENGINE_SRC % {"adr_off": 0}, REGION_START)
    cfg_addr = (REGION_START + len(code1) + 3) & ~3
    park_addr = cfg_addr + HDR_SIZE + PROFILE_SIZE
    adr_pc = (REGION_START + 4 + 4) & ~3          # adr 指令 @+4: PC = 指令地址+4
    adr_off = park_addr - adr_pc
    assert 0 <= adr_off <= 1020 and adr_off % 4 == 0, f"adr 偏移越界: {adr_off}"

    # pass 2: 真实偏移 (指令定长 2B, 布局不变)
    code = _assemble(ENGINE_SRC % {"adr_off": adr_off}, REGION_START)
    assert len(code) == len(code1), "两遍长度不一致"
    total = len(code) + (cfg_addr - (REGION_START + len(code))) + CFG_SIZE
    assert total <= REGION_SIZE, f"引擎+配置超限: {total} > {REGION_SIZE}"
    return verify_engine(code, cfg_addr, park_addr)


def verify_engine(code, cfg_addr, park_addr):
    """capstone 严格校验: 仅 16 位指令 (bl 除外), 分支目标受限, adr 指向配置块."""
    insns = list(_md.disasm(code, REGION_START))
    assert sum(i.size for i in insns) == len(code), "反汇编未完整覆盖代码"
    labels_ok = True
    for ins in insns:
        if ins.size == 4 and ins.mnemonic not in ("bl",):
            raise AssertionError(f"非法宽指令 @{ins.address:#x}: {ins.mnemonic} {ins.op_str}")
        if ins.group(capstone.CS_GRP_JUMP) or ins.mnemonic in ("b", "bl"):
            op = ins.operands[0]
            if op.type == capstone.arm.ARM_OP_REG:
                # 寄存器间接跳转只允许 tri 的 `bx lr`
                if not (ins.mnemonic == "bx" and ins.op_str == "lr"):
                    raise AssertionError(f"意外的间接跳转 @{ins.address:#x}: {ins.mnemonic} {ins.op_str}")
                continue
            tgt = op.imm
            if ins.mnemonic == "bl":
                inside = REGION_START <= tgt < REGION_START + len(code)
            else:
                inside = REGION_START <= tgt < REGION_START + len(code) or tgt == STOCK_DARK_TAIL
            if not inside:
                raise AssertionError(f"分支目标越界 @{ins.address:#x} -> {tgt:#x}")
        if ins.mnemonic in ("adr", "add") and "pc" in ins.op_str:
            tgt = ((ins.address + 4) & ~3) + ins.operands[1].imm
            if tgt != park_addr:
                raise AssertionError(f"adr 目标错误: {tgt:#x} != {park_addr:#x}")
    listing = []
    for ins in insns:
        listing.append(f"{ins.address:#09x}: {ins.bytes.hex(' '):<11s} {ins.mnemonic:<8s} {ins.op_str}")
    return {
        "code": code,
        "code_len": len(code),
        "cfg_addr": cfg_addr,
        "drive_addr": cfg_addr + HDR_SIZE,
        "park_addr": park_addr,
        "listing": listing,
    }


if __name__ == "__main__":
    e = build_engine()
    print(f"引擎代码 {e['code_len']}B @ {REGION_START:#07x}-{REGION_START + e['code_len']:#07x}")
    print(f"配置块   {CFG_SIZE}B @ {e['cfg_addr']:#07x}  (行驶 {e['drive_addr']:#07x}, 停车 {e['park_addr']:#07x})")
    used = e['park_addr'] + PROFILE_SIZE - REGION_START
    print(f"区域占用 {used}/{REGION_SIZE}B, 余量 {REGION_SIZE - used}B")
    print("\n".join(e["listing"]))
    meta = {k: (v.hex() if isinstance(v, bytes) else v) for k, v in e.items() if k != "listing"}
    meta.update({
        "region_start": REGION_START, "region_end": REGION_END,
        "nop_patch": NOP_PATCH, "threshold_addr": THRESHOLD_ADDR, "boost_addr": BOOST_ADDR,
        "stock_dark_tail": STOCK_DARK_TAIL, "magic": MAGIC.decode(), "version": VERSION,
        "hdr_size": HDR_SIZE, "profile_size": PROFILE_SIZE, "effects": EFFECTS,
    })
    (WORK / "engine_v2.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    (WORK / "engine_v2.lst").write_text("\n".join(e["listing"]), encoding="utf-8")
    print("\n✓ 已写出 work/engine_v2.json + work/engine_v2.lst")
