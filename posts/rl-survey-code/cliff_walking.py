#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
悬崖行走（Sutton & Barto 教材例 6.6）：Q-learning 对比 Sarsa。第 4 章用。

    . . . . . . . . . . . .
    . . . . . . . . . . . .
    . . . . . . . . . . . .
    S C C C C C C C C C C G      C = 悬崖

设定照教材：每一步 -1；走进悬崖 -100，并立刻被送回起点（这一局继续）；不打折；ε = 0.1。
教材的图是单次运行；这里跑 100 次取平均，曲线更平滑。学习率 α = 0.5（教材正文没写，这是我们的选择）。

运行：  uv run --with numpy python3 cliff_walking.py
"""
from collections import Counter

import numpy as np

ROWS, COLS = 4, 12
START, GOAL = (3, 0), (3, 11)
CLIFF = {(3, c) for c in range(1, 11)}
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # 上 下 左 右
EPS, ALPHA, GAMMA = 0.1, 0.5, 1.0


def step(s, a):
    r = min(max(s[0] + MOVES[a][0], 0), ROWS - 1)
    c = min(max(s[1] + MOVES[a][1], 0), COLS - 1)
    s2 = (r, c)
    if s2 in CLIFF:
        return START, -100.0, False
    if s2 == GOAL:
        return s2, -1.0, True
    return s2, -1.0, False


def run_once(algo, episodes=500, seed=0):
    """algo = "q"（Q-learning）或 "sarsa"。返回 (Q 表, 每局的总分)。"""
    rng = np.random.default_rng(seed)
    Q = np.zeros((ROWS, COLS, 4))

    def choose(s):
        if rng.random() < EPS:
            return int(rng.integers(4))
        q = Q[s]
        return int(rng.choice(np.flatnonzero(q == q.max())))

    totals = []
    for _ in range(episodes):
        s, a, total = START, choose(START), 0.0
        for _ in range(2000):
            s2, r, done = step(s, a)
            total += r
            a2 = choose(s2)
            if done:
                target = r
            elif algo == "q":
                target = r + GAMMA * Q[s2].max()  # 假设下一步会选最好的动作
            else:
                target = r + GAMMA * Q[s2][a2]  # 老老实实按自己实际选的动作
            Q[s][a] += ALPHA * (target - Q[s][a])
            s, a = s2, a2
            if done:
                break
        totals.append(total)
    return Q, np.array(totals)


def greedy_path(Q, max_steps=60):
    s, path = START, [START]
    for _ in range(max_steps):
        s, _, done = step(s, int(np.argmax(Q[s])))
        path.append(s)
        if done:
            break
    return tuple(path)


def experiment(n_runs=100, episodes=500):
    """返回 {算法: (每局平均总分, 各次运行最终贪心路线的计数)}。"""
    out = {}
    for algo in ("q", "sarsa"):
        rewards = np.zeros((n_runs, episodes))
        paths = []
        for k in range(n_runs):
            Q, rw = run_once(algo, episodes, seed=k)
            rewards[k] = rw
            paths.append(greedy_path(Q))
        out[algo] = (rewards.mean(axis=0), Counter(paths))
    return out


if __name__ == "__main__":
    res = experiment()
    for algo, name in (("q", "Q-learning"), ("sarsa", "Sarsa")):
        mean_curve, paths = res[algo]
        reached = {p: n for p, n in paths.items() if p[-1] == GOAL}
        lengths = Counter()
        for p, n in paths.items():
            if p[-1] == GOAL:
                lengths[len(p) - 1] += n
        top, top_n = max(reached.items(), key=lambda kv: kv[1])
        print(f"{name}：最后 100 局平均每局总分 {mean_curve[-100:].mean():.1f}；"
              f"100 次运行里 {sum(reached.values())} 次的贪心路线能走到终点")
        print(f"  贪心路线的步数分布：{dict(sorted(lengths.items()))}")
        print(f"  最常见的一条（{top_n} 次，{len(top) - 1} 步）：{top}")
    q_mean, q_paths = res["q"]
    s_mean, s_paths = res["sarsa"]
    q_top = max((p for p in q_paths if p[-1] == GOAL), key=lambda p: q_paths[p])
    s_top = max((p for p in s_paths if p[-1] == GOAL), key=lambda p: s_paths[p])
    assert len(q_top) - 1 == 13, "Q-learning 学到的应该是贴着悬崖边的 13 步最短路"
    assert len(s_top) - 1 > 13, "Sarsa 学到的应该是更长、更安全的路"
    assert min(r for r, _ in s_top) < 2, "Sarsa 的路线应该离开悬崖旁边那一行"
    assert s_mean[-100:].mean() > q_mean[-100:].mean(), "Sarsa 的在线成绩应该更好"
    print("\n全部 assert 通过。")
