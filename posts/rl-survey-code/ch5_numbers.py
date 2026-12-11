#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第 5 章用到的几个数字。纯 Python，不需要 numpy：

    python3 -I ch5_numbers.py

1. 84×84 的黑白画面一共有多少种（每个像素只分黑、白两种，已经是最保守的算法）
2. 按 Mnih 等 2013 论文写的网络结构，推算 Q 网络大约有多少个参数（卷积不补边）
3. 迷宫的 Q 表有多少个数，用来做对比
"""
import math

# 1. 画面数
pixels = 84 * 84
digits = pixels * math.log10(2)
print(f"84×84 个像素，每个只分黑白：2^{pixels} ≈ 10^{digits:.0f} 种画面")
assert pixels == 7056 and round(digits) == 2124

# 2. 参数个数
def conv(in_ch, out_ch, k):
    return out_ch * (in_ch * k * k) + out_ch


def out_size(n, k, stride):
    return (n - k) // stride + 1


s1 = out_size(84, 8, 4)  # 第一层卷积之后的边长
s2 = out_size(s1, 4, 2)  # 第二层卷积之后的边长
assert (s1, s2) == (20, 9)
flat = s2 * s2 * 32
fc = flat * 256 + 256
for n_actions in (4, 18):
    out = 256 * n_actions + n_actions
    total = conv(4, 16, 8) + conv(16, 32, 4) + fc + out
    print(f"动作数 {n_actions:>2}：卷积 1 {conv(4, 16, 8):,} + 卷积 2 {conv(16, 32, 4):,} "
          f"+ 全连接 {fc:,} + 输出 {out:,} = {total:,}")
assert conv(4, 16, 8) == 4112 and conv(16, 32, 4) == 8224 and fc == 663808
assert 677_000 < conv(4, 16, 8) + conv(16, 32, 4) + fc + (256 * 4 + 4) < 678_000

# 3. 迷宫 Q 表
table = 13 * 4
print(f"迷宫的 Q 表：13 个能走的格子 × 4 个方向 = {table} 个数")
assert table == 52
print("\n全部 assert 通过。")
