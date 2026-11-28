#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MochiCrypt 3.2c 脱壳：从加壳 SWF 还原出真正的游戏本体 SWF。

原理（对应加壳器 mochicrypt.Preloader.finish()）：
  * 载荷是最后一个 DefineBinaryData 标签里的二进制块；
  * 块的最后 32 字节是 RC4 密钥；
  * 用该密钥对块的前 min(len-32, 131072) 字节做 RC4；
  * 解出来的前缀是 zlib 流，uncompress 之后得到游戏 SWF。

用法：
  python decrypt_mochicrypt.py <加壳的.swf> <输出.swf>
"""
import struct
import sys
import zlib


def load_body(data: bytes) -> bytes:
    sig = data[:3]
    body = data[8:]
    if sig == b"CWS":
        body = zlib.decompress(body)
    if not (sig == b"CWS" or sig == b"FWS"):
        raise ValueError("不是 SWF 文件：%r" % sig)
    return body


def iter_tags(body: bytes):
    nbits = body[0] >> 3
    pos = (5 + 4 * nbits + 7) // 8 + 4  # RECT + frameRate + frameCount
    while pos + 2 <= len(body):
        hdr = struct.unpack_from("<H", body, pos)[0]
        code = hdr >> 6
        length = hdr & 0x3F
        pos += 2
        if length == 0x3F:
            length = struct.unpack_from("<I", body, pos)[0]
            pos += 4
        yield code, pos, length
        pos += length
        if code == 0:
            break


def rc4_prefix(buf: bytearray, key: bytes, count: int) -> None:
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i & 0x1F]) & 0xFF
        s[i], s[j] = s[j], s[i]
    i = j = 0
    for k in range(count):
        i = (i + 1) & 0xFF
        u = s[i]
        j = (j + u) & 0xFF
        v = s[j]
        s[i] = v
        s[j] = u
        buf[k] ^= s[(u + v) & 0xFF]


def decrypt(swf_path: str, out_path: str) -> None:
    data = open(swf_path, "rb").read()
    body = load_body(data)

    payload = None
    for code, pos, length in iter_tags(body):
        if code == 87 and length > 1_000_000:  # DefineBinaryData
            payload = body[pos:pos + length]
    if payload is None:
        raise SystemExit("没有找到大块 DefineBinaryData，可能不是 MochiCrypt 加壳")

    # 标签载荷前面有字符 id 等头部，逐个偏移尝试，取能正常 zlib 解压的那个。
    for offset in range(0, 17):
        chunk = bytearray(payload[offset:])
        if len(chunk) < 64:
            continue
        n = len(chunk) - 32
        key = chunk[-32:]
        rc4_prefix(chunk, key, min(n, 131072))
        try:
            dec = zlib.decompress(bytes(chunk))
        except zlib.error:
            continue
        if dec[:3] not in (b"FWS", b"CWS", b"ZWS"):
            continue
        open(out_path, "wb").write(dec)
        print("脱壳成功：offset=%d，输出 %s（%d 字节）" % (offset, out_path, len(dec)))
        return

    raise SystemExit("RC4/zlib 尝试全部失败")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        raise SystemExit(1)
    decrypt(sys.argv[1], sys.argv[2])
