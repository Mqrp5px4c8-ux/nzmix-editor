# NZMIX v2 灯效定制工具

## 概述

本项目实现了 NZMIX 灯效固件的深度定制能力，对标 F2z 的能力：

- **v1**: 第三方"紫色爆闪"画布的参数化复刻
- **v2**: 原地灯效引擎（Thumb-1 汇编 ≤250B）+ 行驶/停车分控 + 色轮调色

## 核心成果

### 1. 原地引擎 (0x7652-0x7758)

- 代码大小: 202 字节
- 指令集: 全 Thumb-1（除 4 条 `bl` 外）
- 配置块: NG02 头(8B) + 行驶(8B) + 停车(8B)
- 区域占用: 226/262 字节，余量 36 字节

### 2. 补丁点

| 地址 | 类型 | 说明 |
|------|------|------|
| 0x7650 | NOP | 原厂 `ble 0x7686` → nop (引擎接管全部 <8000 的速度) |
| 0x7938 | 16 位字面量 | 停车/行驶分界阈值（默认 0x0549 = 1345） |
| 0x140A7 | 单字节 | Boost 标志（0x00=关闭, 0xE0=开启） |

### 3. 效果列表

| ID | 名称 | 速率位上限 |
|----|------|-----------|
| 0 | 爆闪 | 7 |
| 1 | 常亮 | 0 |
| 2 | 呼吸 | 3 |
| 3 | 彩虹 | 3 |
| 4 | 探针 | 3 |
| 5 | 熄灭 | - |

### 4. 配置块格式

```
+0x00: 'N' 'G' '0' '2'   // 魔数
+0x04: version (2)       // 版本号
+0x05: boost (0/1)       // Boost 标志
+0x06-0x07: 保留
+0x08: effect (0-5)      // 行驶效果
+0x09: rate (0-3)        // 行驶速率位
+0x0A-0x0D: RGB A        // 行驶 A 色
+0x0E-0x11: RGB B        // 行驶 B 色
+0x12: effect (0-5)      // 停车效果
+0x13: rate (0-3)        // 停车速率位
+0x14-0x17: RGB A        // 停车 A 色
+0x18-0x1B: RGB B        // 停车 B 色
```

## 文件说明

### 脚本

| 文件 | 说明 |
|------|------|
| `scripts/ninebot_tea.py` | TEA 解密/加密实现（与 Java 版逐指令等价） |
| `scripts/nzmix_engine.py` | v2 原地引擎装配（keystone 两遍装配 + capstone 严格校验） |
| `scripts/nzmix_v2.py` | 固件构建库（v1/v2 构造 + 审计） |
| `scripts/build_ng02.py` | 生成 v2 预设固件（彩虹行驶 + 常亮停车） |

### 固件

| 文件 | 说明 |
|------|------|
| `work/NZMIX_DIS_v314_ng02_rainbow_park_blue.bin` | v2 预设固件（加密） |

### 文档

| 文件 | 说明 |
|------|------|
| `README.md` | 本文档 |
| `work/engine_v2.json` | 引擎元数据 |
| `work/engine_v2.lst` | 引擎反汇编列表 |

## 使用方法

### Python 构建固件

```bash
python scripts/build_ng02.py
```

输出: `work/NZMIX_DIS_v314_ng02_rainbow_park_blue.bin`

### 修改配置

编辑 `scripts/build_ng02.py` 中的 `drive` 和 `park` 参数：

```python
nzmix_v2.build_v2(
    plain,
    drive={"effect": "彩虹", "rate": 2, "rgb_a": [255, 0, 0], "rgb_b": [0, 255, 0]},
    park={"effect": "常亮", "rate": 0, "rgb_a": [0, 255, 0], "rgb_b": [0, 0, 255]},
    threshold=1345,
)
```

### 验证改动范围

```python
from scripts import nzmix_v2

plain = open("work/NZMIX_DIS_v314_stock.plain.bin", "rb").read()
patched = nzmix_v2.build_v2(plain, ...)
ok, diffs = nzmix_v2.audit_patch(plain, patched, v1=False)
assert ok, f"改动越界: {diffs}"
```

## 风险与未验证项

### 高风险

1. **Unicorn 仿真不稳定**: M0/M3 模型对外设访问（尤其是未定义区域）处理不稳定，无法完整验证引擎行为。建议在实际设备上测试。

2. **启动状态机**: 原厂调度函数从上电到灯效路径需要几十个 tick 且依赖多个车辆状态标志（骑行状态、充电状态等），仿真未覆盖该路径。

3. **内存布局假设**: 假设状态基址 `r4 = 0x20000FB9` 和 LED 基址 `r3 = 0x200012B4` 永久固定。不同固件版本可能变化。

### 中风险

1. **补丁点覆盖**: 仅覆盖了 3 个补丁点（NOP、阈值字面量、Boost），未验证其他潜在依赖（如 0x7938 高 16 位）。

2. **引擎代码健壮性**: 引擎代码未做运行时校验（如参数边界、指针有效性），假设调用者总是提供合法输入。

3. **向后兼容**: v1/v2 共享补丁点（NOP、阈值字面量），升级 v2 固件后 v1 编辑器可能无法正确解析。

### 低风险

1. **TEA 密钥假设**: 假设 Ninebot TEA 密钥与 Java 版一致，未验证其他固件版本。

2. **寄存器约定**: 假设调度函数入口约定与原厂/第三方固件一致，未在所有固件版本上验证。

## 技术细节

### 引擎汇编（202B）

```
0x7652: cmp   r0, r5
0x7654: push  {r0-r7}
0x7656: adr   r6, #0xd4
0x7658: bgt   Ldrive
0x765a: b     Lhave
Ldrive:
0x765c: subs  r6, #8
Lhave:
0x765e: ldrb  r7, [r6]
0x7660: ldrb  r1, [r6, #1]
0x7662: ldrb  r0, [r2]
0x7664: cmp   r0, #1
0x7666: beq   Lmode_a
0x7668: cmp   r0, #0
0x766a: bne   Ldark
0x766c: adds  r6, #3
Lmode_a:
0x766e: adds  r6, #2
0x7670: ldrb  r0, [r3, #0xf]
0x7672: adds  r0, #1
0x7674: strb  r0, [r3, #0xf]
0x7676: cmp   r7, #1
0.7678: blo   Lstrobe
0.767a: beq   Lsolid
0.767c: cmp   r7, #2
0.767e: beq   Lbreath
0.7680: cmp   r7, #3
0.7682: beq   Lrainbow
0.7684: cmp   r7, #4
0.7686: beq   Lprobe
Ldark:
0.7688: movs  r2, #0
0.768a: b     Lscale
Lstrobe:
0.768c: movs  r2, #1
0.768e: lsls  r2, r1
0.7690: ands  r0, r2
0.7692: bne   Ldark
Lsolid:
0.7694: movs  r2, #1
0.7696: lsls  r2, r2, #8
Lscale:
0.7698: movs  r5, #3
Lscale_loop:
0.769a: ldrb  r1, [r6]
0.769c: muls  r1, r2
0.769e: lsrs  r1, r1, #8
0.7660: strb  r1, [r3, #9]
0.7662: strb  r1, [r3, #0xc]
0.7664: adds  r6, #1
0.7666: adds  r3, #1
0.7668: subs  r5, #1
0.766a: bne   Lscale_loop
0.766c: subs  r3, #3
Ltail:
0.766e: pop   {r0-r7}
0.7670: b     #0x80075dc
Lbreath:
0.7672: lsrs  r0, r1
0.7674: movs  r2, #0x1f
0.7676: ands  r0, r2
0.7678: bl    Ltri
0.767a: b     Lscale
Ltri:
0.767c: cmp   r0, #15
0.767e: bhi   Ltri_dn
0.7680: mov   r2, r0
0.7682: b     Ltri_mul
Ltri_dn:
0.7684: rsbs  r2, r0, #0
0.7686: adds  r2, #31
Ltri_mul:
0.7688: mov   r1, r2
0.768a: lsls  r2, r2, #4
0.768c: add   r2, r1
0.768e: bx    lr
Lrainbow:
0.7690: lsrs  r0, r1
0.7692: movs  r7, #0x1f
0.7694: ands  r0, r7
0.7696: bl    Ltri
0.7698: strb  r2, [r3, #9]
0.769a: strb  r2, [r3, #0xc]
0.769c: adds  r0, #11
0.769e: ands  r0, r7
0.7700: bl    Ltri
0.7702
```