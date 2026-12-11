#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第 10 章的"迷宫擂台"：同一座迷宫，把前面各章的算法放到一起比。
比什么：要走多少局，才能让"直接照着走"（每格只选最大的那个方向）的成绩升到 1.5（最优是 1.81）。
所有算法都用前面各章里各自挑出来的最好步长；每种 20 次独立运行，取中位数。
动态规划不走任何一局，但它要一份完整的地图，单独列一行。

运行：uv run --with numpy python3 ch10_arena.py          （约几分钟）
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ch6_policy_gradient import GAMMA, NONTERM, S0, T, J, train
from ch7_ppo_clip import EPS, ppo_train
from ch9_grpo_lite import grpo_train
from maze_core import START, value_iteration

REACH = 1.5


def greedy_J(H):
    """"直接照着走"的成绩：每格只选偏好（或 Q 值）最大的那个方向（并列时取第一个），精确算出从起点出发的成绩。"""
    G = [[0.0] * 4 for _ in H]
    for i, row in enumerate(H):
        row = list(row)
        G[i][max(range(4), key=lambda a: row[a])] = 40.0
    return J(G)


def q_learning_curve(alpha=0.5, eps=0.2, episodes=3000, seed=0, record_every=10, max_steps=100):
    """第 4 章的表格型 Q-learning（ε-贪心），每 record_every 局记一次"直接照着走"的成绩。"""
    rng = random.Random(seed)
    Q = [[0.0] * 4 for _ in NONTERM]
    curve = [(0, greedy_J(Q))]
    for ep in range(1, episodes + 1):
        s = S0
        for _ in range(max_steps):
            if rng.random() < eps:
                k = rng.randrange(4)
            else:
                best = max(Q[s])
                k = rng.choice([a for a in range(4) if Q[s][a] == best])
            j, r, done = T[s][k]
            target = r if done else r + GAMMA * max(Q[j])
            Q[s][k] += alpha * (target - Q[s][k])
            if done:
                break
            s = j
        if ep % record_every == 0:
            curve.append((ep, greedy_J(Q)))
    return curve


def summarize(curves):
    hits = [next((x for x, y in c if y >= REACH), None) for c in curves]
    reached = [h for h in hits if h is not None]
    finals = [c[-1][1] for c in curves]
    return dict(reached=len(reached), median=float(np.median(reached)) if reached else None,
                good_final=sum(1 for f in finals if f >= REACH))


METHODS = [
    ("Q-learning（ε=0.2，步长 0.5）", lambda s: q_learning_curve(seed=s)),
    ("REINFORCE（步长 0.02）", lambda s: train("reinforce", 0.02, seed=s, record_every=10, metric=greedy_J)[1]),
    ("REINFORCE + 基线（步长 0.2）", lambda s: train("baseline", 0.2, seed=s, record_every=10, metric=greedy_J)[1]),
    ("Actor-Critic（步长 1.0）", lambda s: train("actor_critic", 1.0, seed=s, record_every=10, metric=greedy_J)[1]),
    ("PPO 剪切（步长 0.02，同批用 10 次）", lambda s: ppo_train(0.02, 10, EPS, seed=s, metric=greedy_J)[1]),
    ("GRPO 缩影（步长 0.1，同批用 10 次）", lambda s: grpo_train(0.1, seed=s, metric=greedy_J)[1]),
]


if __name__ == "__main__":
    n_seeds = 5 if "--quick" in sys.argv else 20
    # ---- 动态规划：不走任何一局，但要完整的地图
    V, hist = value_iteration()
    sweeps = len(hist) - 2  # 第 6 轮之后不再变化，第 7 轮只是确认（与第 2 章一致）
    print(f"动态规划（值迭代）：{sweeps} 轮扫描后收敛，起点的价值 {V[START]:.4f}（需要完整的地图）")
    table = {}
    for name, fn in METHODS:
        curves = [fn(s) for s in range(n_seeds)]
        t = summarize(curves)
        table[name] = t
        print(f"{name:22s} 直接照着走的成绩到 {REACH}：{t['reached']:2d}/{n_seeds} 次，中位局数 {t['median']}；"
              f"训练结束时成绩 ≥ {REACH} 的有 {t['good_final']}/{n_seeds} 次")
    if "--quick" not in sys.argv:
        assert sweeps == 6 and abs(V[START] - 1.8098) < 1e-4
        # ---- 把正文里引用的数字钉住（10 局一个检查点；中位局数）
        exp = {"Q-learning（ε=0.2，步长 0.5）": 20.0, "REINFORCE（步长 0.02）": 105.0, "REINFORCE + 基线（步长 0.2）": 20.0,
               "Actor-Critic（步长 1.0）": 20.0, "PPO 剪切（步长 0.02，同批用 10 次）": 60.0, "GRPO 缩影（步长 0.1，同批用 10 次）": 65.0}
        for name, med in exp.items():
            t = table[name]
            assert t["median"] == med and t["reached"] == n_seeds and t["good_final"] == n_seeds, (name, t)
        print("全部断言通过")
