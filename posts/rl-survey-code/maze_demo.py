#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
迷宫小实验：把正文里用到的算例数字都算一遍，并用 assert 与正文对齐。

运行：  uv run --with numpy python3 maze_demo.py
（本机自带的 python3 没装 numpy，所以用 uv 临时带上它。）

输出里的每个数字，都是正文某一章的算例来源。assert 全过，才能放进正文。
"""
from collections import deque

import numpy as np

from maze_core import (ACTIONS, GAMMA, GOAL, PIT, START, WALL, cells, greedy_path,
                       path_return, q_learning, q_star, random_walk_curves, step,
                       value_iteration)


def show_grid(title, V):
    print(title)
    for r in range(4):
        row = []
        for c in range(4):
            s = (r, c)
            row.append("  墙  " if s == WALL else ("  坑  " if s == PIT else ("  终  " if s == GOAL else f"{V[s]:6.2f}")))
        print("  " + " ".join(row))


def steps_to_goal():
    """每个格子到终点最少几步（墙和坑过不去；终点只能从没被坑挡住的邻居进）。"""
    dist = {GOAL: 0}
    queue = deque([GOAL])
    while queue:
        cur = queue.popleft()
        for dr, dc in ACTIONS.values():
            nxt = (cur[0] + dr, cur[1] + dc)
            if not (0 <= nxt[0] < 4 and 0 <= nxt[1] < 4) or nxt in (WALL, PIT) or nxt in dist:
                continue
            dist[nxt] = dist[cur] + 1
            queue.append(nxt)
    return dist


# ───────────────────────── 第 1 章：回报 ─────────────────────────
print("【第 1 章】沿一条路走，总分（回报）是多少")
best = ["下", "下", "下", "右", "右", "右"]
bump = ["下", "左", "下", "下", "右", "右", "右"]  # 第二步往左撞边界，原地不动，多扣 1 分
pit = ["下", "下", "右", "右", "右"]  # 走到坑里
g_best, g_bump, g_pit = path_return(best), path_return(bump), path_return(pit)
print(f"  最短的路（6 步）：回报 = {g_best:.4f}")
print(f"  中途撞了一次边界（7 步）：回报 = {g_bump:.4f}")
print(f"  走进坑里（5 步）：回报 = {g_pit:.4f}")
print(f"  4 个方向走 20 步，一共 4^20 = {4 ** 20:,} 条路（约 {4 ** 20 / 1e12:.2f} 万亿）")
assert abs(g_best - 1.8098) < 1e-4
assert abs(g_bump - 0.6288) < 1e-4
assert abs(g_pit - (-10.0)) < 1e-9
assert 4 ** 20 == 1_099_511_627_776

# ───────────────────────── 第 2 章：值迭代 ─────────────────────────
print("\n【第 2 章】值迭代：数字从终点往外一圈一圈扩散")
V, hist = value_iteration()
k_conv = next(k for k in range(len(hist) - 1) if max(abs(hist[k + 1][s] - hist[k][s]) for s in V) < 1e-12)
print(f"  第 {k_conv} 轮之后再算，数字不再变化")
for k in (1, 2, 3, k_conv):
    show_grid(f" 第 {k} 轮之后：", hist[k])
dist = steps_to_goal()
for s in cells():
    if s in (GOAL, PIT):
        continue
    d = dist[s]
    expected = -(1 - GAMMA ** (d - 1)) / (1 - GAMMA) + 10 * GAMMA ** (d - 1)
    assert abs(V[s] - expected) < 1e-9, (s, V[s], expected)
assert k_conv == 6 and dist[START] == 6
n_sweeps = len(hist) - 1
n_live = len([s for s in cells() if s not in (GOAL, PIT)])
print(f"  一共做了 {n_sweeps} 轮，每轮 {n_live} 个格子 × 4 个方向，合计 {n_sweeps * n_live * 4} 次小计算")
assert (n_sweeps, n_live, n_sweeps * n_live * 4) == (7, 13, 364)
assert abs(V[START] - g_best) < 1e-9  # 起点的价值 = 最短路的回报
print(f"  起点价值 V(起点) = {V[START]:.4f}，和第 1 章最短路的回报一致")

Q = q_star(V)
print("  坑旁边的两个格子，往不同方向走的价值：")
for s in ((2, 2), (1, 3)):
    print("   ", s, {a: round(Q[(s, a)], 2) for a in ACTIONS})
assert abs(Q[((2, 2), "右")] - (-10.0)) < 1e-9 and abs(Q[((2, 2), "下")] - 8.0) < 1e-9
assert abs(Q[((1, 3), "下")] - (-10.0)) < 1e-9 and abs(Q[((1, 3), "左")] - 4.58) < 1e-9

# ───────────────────────── 第 3 章：一次 TD 更新（手算例子） ─────────────────────────
print("\n【第 3 章】一次 TD 更新")
alpha, v_s, r, v_next = 0.5, 5.0, -1.0, 8.0
td_error = r + GAMMA * v_next - v_s
v_new = v_s + alpha * td_error
print(f"  原来猜 V(s) = {v_s}，走一步拿到 r = {r}，新格子猜 V(s') = {v_next}")
print(f"  TD 误差 = r + γ·V(s') − V(s) = {td_error:.2f}；更新后 V(s) = {v_new:.2f}")
assert abs(td_error - 1.2) < 1e-9 and abs(v_new - 5.6) < 1e-9

print("  走廊上 TD(0) 对比蒙特卡洛（均方根误差，100 次取平均）：")
curves = random_walk_curves()
for key in (("TD", 0.1), ("MC", 0.02)):
    c = curves[key]
    print(f"   {key[0]} α={key[1]}：第 10 局 {c[10]:.3f}，第 100 局 {c[100]:.3f}")
best_td = min(curves[("TD", a)][100] for a in (0.05, 0.1, 0.15))
best_mc = min(curves[("MC", a)][100] for a in (0.01, 0.02, 0.03, 0.04))
print(f"   第 100 局时最好的 TD：{best_td:.3f}；最好的 MC：{best_mc:.3f}")
assert best_td < best_mc  # S&B 例 6.2 的结论：这个任务上 TD 比固定步长 MC 收敛得更快

# ───────────────────────── 第 4 章：Q-learning ─────────────────────────
print("\n【第 4 章】Q-learning：没有地图，只靠走，能不能学到和动态规划一样的答案")
# 手算例：Q 全从 0 开始，α = 0.5。机器人连着两局都走 (3,1) → (3,2) → 终点。
Qh = {}
traj = [((3, 1), "右", (3, 2), -1.0, False), ((3, 2), "右", (3, 3), 10.0, True)]
for ep in (1, 2):
    for s, a, s2, r, done in traj:
        old = Qh.get((s, a), 0.0)
        target = r if done else r + GAMMA * max(Qh.get((s2, b), 0.0) for b in ACTIONS)
        Qh[(s, a)] = old + 0.5 * (target - old)
    q1, q2 = Qh[((3, 1), "右")], Qh[((3, 2), "右")]
    print(f"  第 {ep} 局之后：Q((3,1),右) = {q1:.2f}，Q((3,2),右) = {q2:.2f}")
    expected = (-0.5, 5.0) if ep == 1 else (1.5, 7.5)
    assert abs(q1 - expected[0]) < 1e-12 and abs(q2 - expected[1]) < 1e-12
EPISODES = 20000
Qlearn, curve = q_learning(episodes=EPISODES, alpha=0.5, eps=0.2, seed=0, q_ref=Q)
for ep, d in curve:
    if ep in (50, 200, 1000, 3000, EPISODES):
        print(f"  跑了 {ep:>5} 局：和最优 Q* 的最大差距 = {d:.4f}")
first_ok = next(ep for ep, d in curve if d < 0.01)
print(f"  差距第一次小于 0.01，是在第 {first_ok} 局")
q3000, _ = q_learning(episodes=3000, alpha=0.5, eps=0.2, seed=0)
diffs3000 = {k: abs(q3000[k] - Q[k]) for k in Q}
worst = max(diffs3000, key=diffs3000.get)
print(f"  跑 3000 局时差得最多的是 {worst}，差 {diffs3000[worst]:.3f}：这类撞边界的动作几乎没人试，学得最慢")
acts, seen = greedy_path(Qlearn)
print(f"  按学到的 Q 走：{' '.join(acts)}，一共 {len(acts)} 步，最后到 {seen[-1]}")
assert curve[-1][1] < 0.01
assert len(acts) == 6 and seen[-1] == GOAL

print("\n全部 assert 通过。")
