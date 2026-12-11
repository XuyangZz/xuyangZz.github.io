#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第 7 章用到的全部数字：PPO 的"剪切"怎么算，以及同一批数据反复用时，剪不剪切的差别。
所有正文里的算例数字都从这里算出来，并用 assert 钉住。

运行：uv run --with numpy python3 ch7_ppo_clip.py          （约几分钟）
迷宫和折扣与前面各章完全一致（maze_core.py）；第 6 章的 softmax 策略、精确成绩 J 直接拿来用（ch6_policy_gradient.py）。
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ch6_policy_gradient import (ACTION_NAMES, GAMMA, NONTERM, S0, T, J, probs, sample_action)

EPS = 0.2


def clip_term(r, A, eps=EPS):
    """PPO 里"一个样本"的目标：min(r·A, clip(r, 1−ε, 1+ε)·A)。"""
    return min(r * A, min(max(r, 1 - eps), 1 + eps) * A)


def softmax_rows(H):
    e = np.exp(H - H.max(axis=1, keepdims=True))
    return e / e.sum(axis=1, keepdims=True)


def collect(H, V, n_ep, rng, max_steps=100):
    """用当前策略走 n_ep 局，返回每一步的 (格子, 动作, 回报 G, 优势 = G − V[格子])。"""
    S, A, G_all = [], [], []
    for _ in range(n_ep):
        s, traj = S0, []
        for _ in range(max_steps):
            k = sample_action(probs(H[s].tolist()), rng)
            j, r, done = T[s][k]
            traj.append((s, k, r))
            if done:
                break
            s = j
        G = 0.0
        out = []
        for (s_, k_, r_) in reversed(traj):
            G = r_ + GAMMA * G
            out.append((s_, k_, G))
        for s_, k_, g_ in reversed(out):
            S.append(s_)
            A.append(k_)
            G_all.append(g_)
    S, A, G_all = np.array(S), np.array(A), np.array(G_all)
    return S, A, G_all, G_all - V[S]


def ppo_train(alpha, K, clip_eps, episodes=3000, n_ep=10, seed=0, beta=0.1, metric=None):
    """一轮 = 用当前策略走 n_ep 局 → 在这批数据上做 K 次梯度上升 → 换一批新的。
    clip_eps=None 表示不剪切（直接最大化 r·A，也就是论文表 1 里的 "No clipping or penalty"）。
    K=1 时就是普通的策略梯度（加基线，一批数据只用一次）。
    返回 (H, 曲线 [(已训练局数, 当前策略的精确成绩 J)])。"""
    rng = random.Random(seed)
    n = len(NONTERM)
    H = np.zeros((n, 4))
    V = np.zeros(n)
    metric = metric or J
    curve = [(0, metric(H.tolist()))]
    for it in range(1, episodes // n_ep + 1):
        S, A, G, adv = collect(H, V, n_ep, rng)
        for s, g in zip(S, G):  # 基线（每格的"平常水平"）用蒙特卡洛回报慢慢学
            V[s] += beta * (g - V[s])
        pi_old = softmax_rows(H)[S, A]
        onehot = np.zeros((len(S), 4))
        onehot[np.arange(len(S)), A] = 1.0
        for _ in range(K):
            P = softmax_rows(H)
            r = P[S, A] / pi_old  # 概率比：新策略选这个动作的概率 ÷ 旧策略的
            if clip_eps is None:
                active = np.ones(len(S), dtype=bool)
            else:  # 好动作（A>0）抬过 1+ε、差动作（A<0）压过 1−ε，就不再给梯度
                active = ~(((adv > 0) & (r > 1 + clip_eps)) | ((adv < 0) & (r < 1 - clip_eps)))
            coef = adv * r * active
            grad = np.zeros_like(H)
            np.add.at(grad, S, coef[:, None] * (onehot - P[S]))
            H = H + alpha * grad
        curve.append((it * n_ep, metric(H.tolist())))
    return H, curve


def summarize(curves, final_threshold=0.0, reach=1.5):
    finals = [c[-1][1] for c in curves]
    hits = [next((x for x, y in c if y >= reach), None) for c in curves]
    reached = [h for h in hits if h is not None]
    return dict(final=float(np.mean(finals)), dead=sum(1 for f in finals if f < final_threshold),
                reached=len(reached), median=float(np.median(reached)) if reached else None,
                auc=float(np.mean([np.mean([y for _, y in c]) for c in curves])))


if __name__ == "__main__":
    # ---- A. 剪切是怎么算的：四个典型情形（ε = 0.2，优势 A = ±2）
    cases = [("好动作，概率比 1.1（还在带内）", 1.1, 2.0), ("好动作，概率比 1.5（抬过头）", 1.5, 2.0),
             ("差动作，概率比 0.5（压过头）", 0.5, -2.0), ("差动作，概率比 1.5（走反了）", 1.5, -2.0)]
    vals = []
    for name, r, A in cases:
        v = clip_term(r, A)
        vals.append(v)
        print(f"{name}：r·A = {r * A:+.2f}，剪切后 = {min(max(r, 1 - EPS), 1 + EPS) * A:+.2f}，取小 = {v:+.2f}")
    assert [round(v, 2) for v in vals] == [2.2, 2.4, -1.6, -3.0]
    # 第 6 章手算的那一步：起点处 "下" 的概率 25% → 34.48%
    r_ch6 = 0.3448 / 0.25
    print(f"第 6 章那步手算：概率比 r = {r_ch6:.3f}，超过 1 + ε = {1 + EPS}；停在 r = 1.2 时，'下'的概率是 {0.25 * 1.2:.2f}")
    assert 1.37 < r_ch6 < 1.38 and abs(0.25 * 1.2 - 0.30) < 1e-12

    # ---- B. 迷宫：同一批数据反复用 K = 10 次，剪不剪切
    if "--quick" in sys.argv:
        n_seeds, alphas = 5, (0.02, 0.1, 0.5)
    else:
        n_seeds, alphas = 20, (0.005, 0.01, 0.02, 0.05, 0.1, 0.2)
    variants = [("一批只用一次（K=1）", 1, None), ("同批用 10 次，不剪切", 10, None), ("同批用 10 次，剪切 ε=0.2", 10, EPS)]
    table = {}
    for name, K, ce in variants:
        for alpha in alphas:
            curves = [ppo_train(alpha, K, ce, seed=s)[1] for s in range(n_seeds)]
            t = summarize(curves)
            table[(name, alpha)] = t
            print(f"{name:14s} α={alpha:<5} 末了成绩均值 {t['final']:6.3f}｜学死 {t['dead']:2d}/{n_seeds}｜"
                  f"达到 1.5：{t['reached']:2d}/{n_seeds}，中位局数 {t['median']}｜曲线下平均 {t['auc']:6.3f}")

    if "--quick" not in sys.argv:
        # ---- 把正文里引用的数字钉住（学死 = 末了成绩还不到 0）
        n1, n2, n3 = (v[0] for v in variants)
        assert table[(n1, 0.02)]["dead"] == 0 and table[(n1, 0.02)]["median"] == 610.0
        assert table[(n1, 0.05)]["dead"] == 0 and table[(n1, 0.05)]["median"] == 225.0
        assert table[(n1, 0.1)]["dead"] == 4 and table[(n1, 0.2)]["dead"] == 13
        assert table[(n2, 0.02)]["dead"] == 3 and table[(n2, 0.05)]["dead"] == 11
        assert table[(n3, 0.02)]["dead"] == 0 and table[(n3, 0.02)]["median"] == 205.0
        assert abs(table[(n3, 0.02)]["final"] - 1.790) < 1e-3
        assert table[(n3, 0.05)]["dead"] == 13
        assert table[(n2, 0.01)]["dead"] == 0 and table[(n2, 0.01)]["median"] == 100.0
        print("全部断言通过")
