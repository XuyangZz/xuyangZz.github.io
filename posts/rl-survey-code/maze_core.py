#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全文共用的 4×4 迷宫，以及几个表格型算法（规则见 写作守则.md 的"迷宫"一节）。

    S . . .
    . # . .
    . . . X
    . . . G

坐标 (行, 列)，左上角是 (0,0)。S 起点，G 终点，X 坑，# 墙。
动作：上、下、左、右，结果确定。撞墙或撞边界，原地不动，照扣 1 分。
奖励：每走一步 -1；走进终点 +10；掉进坑里 -10；走进终点或坑，一局结束。折扣 γ = 0.9。

这个文件只放"东西"（环境和算法），不打印、不画图。运行与核对见 maze_demo.py：
    uv run --with numpy python3 maze_demo.py
"""
import numpy as np

ROWS, COLS = 4, 4
START, GOAL, PIT, WALL = (0, 0), (3, 3), (2, 3), (1, 1)
GAMMA = 0.9
STEP_R, GOAL_R, PIT_R = -1.0, 10.0, -10.0
ACTIONS = {"上": (-1, 0), "下": (1, 0), "左": (0, -1), "右": (0, 1)}
ACTION_NAMES = list(ACTIONS)


def cells():
    """所有能站人的格子（不含墙）。"""
    return [(r, c) for r in range(ROWS) for c in range(COLS) if (r, c) != WALL]


def step(s, a):
    """在格子 s 里做动作 a。返回 (下一格, 奖励, 这一局是否结束)。"""
    dr, dc = ACTIONS[a]
    r, c = s[0] + dr, s[1] + dc
    if not (0 <= r < ROWS and 0 <= c < COLS) or (r, c) == WALL:
        return s, STEP_R, False  # 撞墙或撞边界：原地不动，照扣 1 分
    s2 = (r, c)
    if s2 == GOAL:
        return s2, GOAL_R, True
    if s2 == PIT:
        return s2, PIT_R, True
    return s2, STEP_R, False


def value_iteration(tol=1e-12):
    """值迭代（同步版：每一轮都用上一轮的数）。
    返回 (最终的 V, 每一轮之后的 V 列表)。history[0] 是全 0 的起点，history[k] 是第 k 轮之后。"""
    V = {s: 0.0 for s in cells()}  # 终点和坑的价值恒为 0：一局已经结束，没有"以后"了
    history = [dict(V)]
    while True:
        new = {}
        for s in cells():
            if s in (GOAL, PIT):
                new[s] = 0.0
                continue
            new[s] = max(r + (0.0 if done else GAMMA * V[s2])
                         for s2, r, done in (step(s, a) for a in ACTIONS))
        delta = max(abs(new[s] - V[s]) for s in V)
        V = new
        history.append(dict(V))
        if delta < tol:
            return V, history


def q_star(V):
    """由最优价值 V 反推每个 (格子, 动作) 的最优动作价值。"""
    Q = {}
    for s in cells():
        if s in (GOAL, PIT):
            continue
        for a in ACTIONS:
            s2, r, done = step(s, a)
            Q[(s, a)] = r + (0.0 if done else GAMMA * V[s2])
    return Q


def path_return(actions, start=START):
    """沿着一串动作走，返回折扣后的总分（回报）。"""
    s, g, discount = start, 0.0, 1.0
    for a in actions:
        s, r, done = step(s, a)
        g += discount * r
        discount *= GAMMA
        if done:
            break
    return g


def q_learning(episodes=3000, alpha=0.5, eps=0.2, seed=0, max_steps=100, q_ref=None, record_every=50):
    """表格型 Q-learning，ε-贪心探索。返回 (Q 表, 学习曲线)。
    给了 q_ref（最优 Q*）时，每 record_every 局记一次"和 q_ref 的最大差距"：曲线是 [(局数, 差距), ...]。"""
    rng = np.random.default_rng(seed)
    Q = {(s, a): 0.0 for s in cells() if s not in (GOAL, PIT) for a in ACTIONS}
    curve = []
    for ep in range(1, episodes + 1):
        s = START
        for _ in range(max_steps):
            if rng.random() < eps:
                a = ACTION_NAMES[rng.integers(len(ACTION_NAMES))]
            else:
                best = max(Q[(s, b)] for b in ACTIONS)
                ties = [b for b in ACTIONS if Q[(s, b)] == best]
                a = ties[rng.integers(len(ties))]
            s2, r, done = step(s, a)
            target = r if done else r + GAMMA * max(Q[(s2, b)] for b in ACTIONS)
            Q[(s, a)] += alpha * (target - Q[(s, a)])
            s = s2
            if done:
                break
        if q_ref is not None and ep % record_every == 0:
            curve.append((ep, max(abs(Q[k] - q_ref[k]) for k in q_ref)))
    return Q, curve


def greedy_path(Q, max_steps=20):
    """按 Q 表一路选最大的动作，从起点走到头。返回 (动作串, 经过的格子)。"""
    s, acts, seen = START, [], [START]
    for _ in range(max_steps):
        a = max(ACTIONS, key=lambda b: Q[(s, b)])
        s, _, done = step(s, a)
        acts.append(a)
        seen.append(s)
        if done:
            break
    return acts, seen


def random_walk_curves(n_runs=100, n_episodes=100,
                       td_alphas=(0.05, 0.1, 0.15), mc_alphas=(0.01, 0.02, 0.03, 0.04), seed=0):
    """把迷宫压成一条 5 格的走廊 A B C D E：从 C 出发，每步随机往左或往右；
    从 E 往右出去得 1 分，从 A 往左出去得 0 分；不打折。真实价值是 1/6 … 5/6。
    比较 TD(0) 和固定步长蒙特卡洛，返回 {(方法, α): 每局之后的均方根误差（跑 n_runs 次取平均）}。"""
    rng = np.random.default_rng(seed)
    true_v = np.arange(1, 6) / 6.0
    out = {}
    for method, alphas in (("TD", td_alphas), ("MC", mc_alphas)):
        for alpha in alphas:
            errs = np.zeros((n_runs, n_episodes + 1))
            for run in range(n_runs):
                v = np.full(5, 0.5)
                errs[run, 0] = np.sqrt(np.mean((v - true_v) ** 2))
                for ep in range(n_episodes):
                    s, visited = 2, [2]
                    while True:
                        s2 = s + (1 if rng.random() < 0.5 else -1)
                        term = s2 < 0 or s2 > 4
                        r = 1.0 if s2 > 4 else 0.0
                        if method == "TD":
                            target = r if term else r + v[s2]
                            v[s] += alpha * (target - v[s])
                        if term:
                            break
                        s = s2
                        visited.append(s)
                    if method == "MC":
                        for st in visited:
                            v[st] += alpha * (r - v[st])
                    errs[run, ep + 1] = np.sqrt(np.mean((v - true_v) ** 2))
            out[(method, alpha)] = errs.mean(axis=0)
    return out
