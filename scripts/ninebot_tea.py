"""NinebotTea — 与仓库 NinebotTea.java 逐指令等价的 Python 移植.

XTEA 变体 + CBC 链接 + 每 1024 字节密钥更新 + 尾部 4 字节校验和。
全部 32 位小端、32 轮、DELTA=0x9E3779B9。
"""

MASK = 0xFFFFFFFF
DELTA = 0x9E3779B9
ROUNDS = 32

DEFAULT_KEY = bytes([
    0xFE, 0x80, 0x1C, 0xB2,
    0xD1, 0xEF, 0x41, 0xA6,
    0xA4, 0x17, 0x31, 0xF5,
    0xA0, 0x68, 0x24, 0xF0,
])


def _read32(data, off):
    return int.from_bytes(data[off:off + 4], "little")


def _write32(data, off, v):
    data[off:off + 4] = (v & MASK).to_bytes(4, "little")


def _checksum(data, length):
    s = 0
    for off in range(0, length, 4):
        s = (s + _read32(data, off)) & MASK
    folded = (((s >> 16) & 0xFFFF) | ((s & 0xFFFF) << 16)) & MASK
    return ~folded & MASK


def _initial_key():
    return [_read32(DEFAULT_KEY, i * 4) for i in range(4)]


def _update_key(key):
    out = []
    for index, v in enumerate(key):
        updated = 0
        for b in range(4):
            src = (v >> (b * 8)) & 0xFF
            t = (src + index * 4 + b) & 0xFF
            updated |= t << (b * 8)
        out.append(updated)
    return out


def _pad_and_checksum(data):
    aligned = (len(data) + 3) & ~3
    if aligned & 7 == 0:
        aligned += 4
    padded = bytearray(data) + bytearray(aligned - len(data))
    out = padded + _checksum(padded, aligned).to_bytes(4, "little")
    return bytes(out)


def encrypt(data):
    """加密（自动补齐 + 校验和）。输出长度 = 对齐后长度 + 4。"""
    padded = bytearray(_pad_and_checksum(data))
    key = _initial_key()
    prev = bytearray(8)
    processed = 0
    for off in range(0, len(padded), 8):
        if processed == 1024:
            key = _update_key(key)
            processed = 0
        y = _read32(padded, off) ^ _read32(prev, 0)
        z = _read32(padded, off + 4) ^ _read32(prev, 4)
        s = 0
        for _ in range(ROUNDS):
            s = (s + DELTA) & MASK
            y = (y + ((((z << 4) & MASK) + key[0]) ^ ((z + s) & MASK) ^ (((z >> 5) + key[1]) & MASK))) & MASK
            z = (z + ((((y << 4) & MASK) + key[2]) ^ ((y + s) & MASK) ^ (((y >> 5) + key[3]) & MASK))) & MASK
        _write32(padded, off, y)
        _write32(padded, off + 4, z)
        prev[:] = padded[off:off + 8]
        processed += 8
    return bytes(padded)


def decrypt(data):
    """解密并校验尾部校验和。返回去掉校验和的明文。"""
    if len(data) == 0 or len(data) % 8 != 0:
        raise ValueError("加密固件长度必须是 8 的倍数")
    plain = bytearray(data)
    key = _initial_key()
    prev = bytearray(8)
    processed = 0
    for off in range(0, len(data), 8):
        if processed == 1024:
            key = _update_key(key)
            processed = 0
        y = _read32(data, off)
        z = _read32(data, off + 4)
        s = (DELTA * ROUNDS) & MASK
        for _ in range(ROUNDS):
            z = (z - ((((y << 4) & MASK) + key[2]) ^ ((y + s) & MASK) ^ (((y >> 5) + key[3]) & MASK))) & MASK
            y = (y - ((((z << 4) & MASK) + key[0]) ^ ((z + s) & MASK) ^ (((z >> 5) + key[1]) & MASK))) & MASK
            s = (s - DELTA) & MASK
        _write32(plain, off, y ^ _read32(prev, 0))
        _write32(plain, off + 4, z ^ _read32(prev, 4))
        prev[:] = data[off:off + 8]
        processed += 8
    expected = _read32(plain, len(plain) - 4)
    actual = _checksum(plain, len(plain) - 4)
    if expected != actual:
        raise ValueError("TEA 校验和不匹配（不是有效的 Ninebot 加密固件）")
    return bytes(plain[:len(plain) - 4])
