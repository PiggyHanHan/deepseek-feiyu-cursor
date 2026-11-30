#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
从上游截图里剥离透明角色，产出可复用的图（可重复执行）

输入: assets/bbf/bigbluefish-speaking-transparent.png
      Bai-Cute/big-blue-fish-desktop-pet (Apache-2.0)，角色动画源自 PC2005-cloud/dsh-pet (MIT)
      原图是浅灰底(#f7f7f7) + 白色对话框，需要裁掉对话框、再把纯色背景抠成透明
输出: assets/bbf/figure-transparent.png
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'assets', 'bbf', 'bigbluefish-speaking-transparent.png')
OUT = os.path.join(ROOT, 'assets', 'bbf', 'figure-transparent.png')

CROP_TOP = 258     # 对话框下沿
BG = 247           # 背景灰度
TOL = 6            # 颜色容差


def main():
    im = Image.open(SRC).convert('RGBA')
    im = im.crop((0, CROP_TOP, im.width, im.height))

    a = np.array(im)
    rgb = a[:, :, :3].astype(np.int16)
    # 背景色连通域（只删与画布边缘连通的，角色内部的白色围裙不会误删）
    bgmask = np.abs(rgb - BG).max(axis=2) < TOL
    lab, _ = ndimage.label(bgmask)
    edge_labels = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    edge_labels.discard(0)
    bg = np.isin(lab, list(edge_labels))

    a[bg, 3] = 0
    out = Image.fromarray(a).crop(Image.fromarray(a).getbbox())
    out.save(OUT)
    print('saved', OUT, out.size, 'transparent %.1f%%' % (bg.mean() * 100))


if __name__ == '__main__':
    main()
