#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DeepSeek 大肥鱼 光标包 构建脚本

素材（全透明底，未重绘）：
  Bai-Cute/big-blue-fish-desktop-pet  docs/images/bigbluefish-rest-transparent.png
  角色动画源自 PC2005-cloud/dsh-pet（MIT），本项目 Apache-2.0

只做裁切 / 放大 / 白色描边 / 位移缩放等排版加工。
"""
import os, math, struct, shutil, ctypes
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, 'assets')
DIST = os.path.join(ROOT, 'dist', 'DeepSeekFeiyu')
SRC = os.path.join(ASSETS, 'bbf', 'figure-transparent.png')

SIZES = [32, 48, 64, 96]
PAD = 0.03
HOTSPOT = (0.50, 0.50)


# ---------- 素材装配 ----------
def variant(pad_ratio=PAD):
    """裁到内容 -> 居中成正方形 -> 小幅留边"""
    im = Image.open(SRC).convert('RGBA')
    im = im.crop(im.getbbox())
    w, h = im.size
    side = max(w, h)
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    canvas.alpha_composite(im, ((side - w) // 2, (side - h) // 2))
    p = int(side * pad_ratio)
    out = Image.new('RGBA', (side + p * 2, side + p * 2), (0, 0, 0, 0))
    out.alpha_composite(canvas, (p, p))
    return out


def add_outline(im, px):
    if px <= 0:
        return im
    a = im.getchannel('A')
    dil = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.putalpha(dil)
    return Image.alpha_composite(bg, im)


def resize_rgba(im, s):
    return im.convert('RGBa').resize((s, s), Image.LANCZOS).convert('RGBA')


# ---------- CUR / ANI 打包 ----------
def to_dib(im):
    w, h = im.size
    px = im.load()
    xor = bytearray()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = px[x, y]
            xor += bytes((b, g, r, a))
    mask_row = ((w + 31) // 32) * 4
    mask = bytearray()
    for y in range(h - 1, -1, -1):
        bits = bytearray(mask_row)
        for x in range(w):
            if px[x, y][3] < 128:
                bits[x // 8] |= (0x80 >> (x % 8))
        mask += bits
    bih = struct.pack('<IiiHHIIiiII', 40, w, h * 2, 1, 32, 0,
                      len(xor) + len(mask), 0, 0, 0, 0)
    return bytes(bih) + bytes(xor) + bytes(mask)


def build_cur(images):
    n = len(images)
    header = struct.pack('<HHH', 0, 2, n)
    entries, blobs = b'', b''
    offset = 6 + 16 * n
    for s, im in images:
        dib = to_dib(im)
        hx, hy = int(s * HOTSPOT[0]), int(s * HOTSPOT[1])
        entries += struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0,
                               hx, hy, len(dib), offset)
        blobs += dib
        offset += len(dib)
    return header + entries + blobs


def build_ani(frames_cur, disp_ms=110, name='DeepSeek Feiyu'):
    n = len(frames_cur)
    jiffies = max(1, disp_ms // 10)
    anih = struct.pack('<9I', 36, n, n, 0, 0, 0, 0, jiffies, 1)

    def chunk(cid, data):
        out = cid + struct.pack('<I', len(data)) + data
        return out + (b'\x00' if len(data) % 2 else b'')

    info = chunk(b'INAM', name.encode('ascii') + b'\x00')
    info += chunk(b'IART', b'PC2005-cloud/dsh-pet (MIT)\x00')
    info_list = b'LIST' + struct.pack('<I', len(info) + 4) + b'INFO' + info
    rate = chunk(b'rate', struct.pack('<%dI' % n, *([jiffies] * n)))
    seq = chunk(b'seq ', struct.pack('<%dI' % n, *range(n)))

    fram_body = b''
    for cur in frames_cur:
        fram_body += chunk(b'icon', cur)
    fram_list = b'LIST' + struct.pack('<I', len(fram_body) + 4) + b'fram' + fram_body

    body = b'ACON' + info_list + chunk(b'anih', anih) + rate + seq + fram_list
    return b'RIFF' + struct.pack('<I', len(body)) + body


# ---------- 组装 ----------
def make_static():
    sq = add_outline(variant(), 3)
    return [(s, resize_rgba(sq, s)) for s in SIZES]


def make_frames(frames=8):
    base = add_outline(variant(), 3)
    side = base.size[0]
    padded = int(side * 1.10)
    out = []
    for i in range(frames):
        t = i / frames * 2 * math.pi
        sc = 1.0 + 0.040 * math.sin(t)      # 呼吸
        dy = 0.014 * math.sin(t)            # 轻微上浮
        cur_side = int(round(side * sc))
        f = base.resize((cur_side, cur_side), Image.LANCZOS)
        c = Image.new('RGBA', (padded, padded), (0, 0, 0, 0))
        c.alpha_composite(f, ((padded - cur_side) // 2,
                              int((padded - cur_side) // 2 + dy * padded)))
        out.append([(s, resize_rgba(c, s)) for s in SIZES])
    return out


def verify(path):
    try:
        u32 = ctypes.windll.user32
        u32.LoadCursorFromFileW.restype = ctypes.c_void_p
        h = u32.LoadCursorFromFileW(ctypes.c_wchar_p(path))
        if h:
            u32.DestroyCursor(ctypes.c_void_p(h))
            return True
        return False
    except Exception as e:
        return 'err: %s' % e


def main():
    os.makedirs(DIST, exist_ok=True)

    still = make_static()
    p = os.path.join(DIST, 'feiyu.cur')
    open(p, 'wb').write(build_cur(still))
    print('static cur:', os.path.getsize(p), 'bytes, load ok =', verify(p))

    frames = make_frames()
    p3 = os.path.join(DIST, 'feiyu-anim.ani')
    open(p3, 'wb').write(build_ani([build_cur(fr) for fr in frames]))
    print('anim ani  :', os.path.getsize(p3), 'bytes, load ok =', verify(p3))

    # 预览图
    for s, im in still:
        im.save(os.path.join(DIST, 'feiyu_%d.png' % s))
    gif = []
    for fr in frames:
        im = dict(fr)[64].convert('RGBA')
        bg = Image.new('RGBA', im.size, (30, 31, 34, 255))
        bg.alpha_composite(im)
        gif.append(bg.convert('RGB'))
    gif[0].save(os.path.join(DIST, 'anim-preview.gif'), save_all=True,
                append_images=gif[1:], duration=110, loop=0)

    shutil.copy(SRC, os.path.join(DIST, 'source-artwork.png'))
    print('done ->', DIST)


if __name__ == '__main__':
    main()
