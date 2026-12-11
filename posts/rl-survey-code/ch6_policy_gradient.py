#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第 6 章用到的全部数字：策略梯度、基线、Actor-Critic，以及连续动作的高斯策略。
所有正文里的算例数字都从这里算出来，并用 assert 钉住。

运行：uv run --with numpy python3 ch6_policy_gradient.py          （约几十秒到两三分钟）
迷宫和折扣与前面各章完全一致（maze_core.py）：4×4，γ = 0.9。
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from maze_core import (ACTION_NAMES, GAMMA, GOAL, PIT, START, cells, path_return, step,
                       value_iteration)

# ---------------------------------------------------------------- 迷宫的转移表
NONTERM = [s for s in cells() if s not in (GOAL, PIT)]  # 13 个能走的格子
IDX = {s: i for i, s in enumerate(NONTERM)}
T = [[None] * 4 for _ in NONTERM]  # T[格][动作] = (下一格编号 或 -1, 奖励, 是否结束)
for s in NONTERM:
    for k, a in enumerate(ACTION_NAMES):
        s2, r, done = step(s, a)
        T[IDX[s]][k] = (IDX.get(s2, -1), r, done)
S0 = IDX[START]


def probs(h):
    """softmax：把四个"偏好"变成四个概率。"""
    m = max(h)
    e = [math.exp(x - m) for x in h]
    z = sum(e)
    return [x / z for x in e]


def exact_V(H):
    """按当前策略（每格四个偏好 H）精确算出每格的价值 V^π。解一个 13 元一次方程组。"""
    n = len(NONTERM)
    P = np.zeros((n, n))
    rr = np.zeros(n)
    for i in range(n):
        p = probs(H[i])
        for k in range(4):
            j, r, done = T[i][k]
            rr[i] += p[k] * r
            if not done:
                P[i, j] += p[k] * GAMMA
    return np.linalg.solve(np.eye(n) - P, rr)


def J(H):
    """策略的"成绩"：从起点出发，期望的折扣总分。"""
    return float(exact_V(H)[S0])


def sample_action(p, rng):
    u, k, c = rng.random(), 0, p[0]
    while u > c and k < 3:
        k += 1
        c += p[k]
    return k


# ---------------------------------------------------------------- 三种学法
def train(method, alpha, beta=0.1, episodes=3000, seed=0, record_every=25, max_steps=100, metric=None):
    """method: 'reinforce'  只用整局的回报 G_t（Williams 1992）
               'baseline'   回报减去"这一格平常能拿多少"（基线，V 用蒙特卡洛学）
               'actor_critic' 一步 TD：用 r + γV(s') − V(s) 当评分（评论家用 TD 学）
    返回 (H, 曲线)：曲线 = [(已训练局数, 当前策略的精确成绩 J)]。"""
    rng = random.Random(seed)
    n = len(NONTERM)
    H = [[0.0] * 4 for _ in range(n)]  # 偏好（softmax 之前的数），全 0 = 四个方向各 25%
    V = [0.0] * n
    metric = metric or J  # 默认记随机策略本身的成绩；第 10 章的擂台改记"直接照着走"的成绩
    curve = [(0, metric(H))]
    for ep in range(1, episodes + 1):
        s, traj = S0, []
        discount = 1.0
        for t in range(max_steps):
            p = probs(H[s])
            k = sample_action(p, rng)
            j, r, done = T[s][k]
            if method == "actor_critic":  # 边走边学：每一步立刻更新
                delta = r + (0.0 if done else GAMMA * V[j]) - V[s]
                V[s] += beta * delta
                for kk in range(4):
                    H[s][kk] += alpha * discount * delta * ((1.0 if kk == k else 0.0) - p[kk])
                discount *= GAMMA
            else:
                traj.append((s, k, r, p))
            if done:
                break
            s = j
        if method != "actor_critic":  # 整局走完再回头更新
            G, discount_t = 0.0, GAMMA ** (len(traj) - 1)
            for t in range(len(traj) - 1, -1, -1):
                s_t, k_t, r_t, p_t = traj[t]
                G = r_t + GAMMA * G
                score = G - (V[s_t] if method == "baseline" else 0.0)
                if method == "baseline":
                    V[s_t] += beta * (G - V[s_t])
                for kk in range(4):
                    H[s_t][kk] += alpha * discount_t * score * ((1.0 if kk == k_t else 0.0) - p_t[kk])
                discount_t /= GAMMA
        if ep % record_every == 0:
            curve.append((ep, metric(H)))
    return H, curve


def greedy_actions(H, max_steps=20):
    s, acts = S0, []
    for _ in range(max_steps):
        k = max(range(4), key=lambda x: H[s][x])
        acts.append(ACTION_NAMES[k])
        j, _, done = T[s][k]
        if done:
            break
        s = j
    return acts


# ---------------------------------------------------------------- 连续动作：高斯策略
def joint_reward(a):
    """机械臂关节转到 a 度。转到 30 度刚好够到东西，扣 0 分；偏离越远，扣得越多（按偏差的平方）。
    转到 0 度扣 1 分。"""
    return -((a - 30.0) / 30.0) ** 2


def gaussian_step(mu, psi, b, a, alpha):
    """高斯策略的一次更新（Williams 1992 第 6 节）。策略是正态分布 N(μ, σ²)，σ = exp(ψ)。
    "特征资格"（让这个动作更可能的方向）：∂ln g/∂μ = (a−μ)/σ²，对 ψ 是 ((a−μ)/σ)² − 1。
    学习率给 μ 取 ασ²（论文里"合理的算法"），给 ψ 取 α。
    返回 (新 μ, 新 ψ)。b 是"近期平均奖励"，只用过去的奖励，不含这一次。"""
    sigma = math.exp(psi)
    r = joint_reward(a)
    e_mu = (a - mu) / sigma ** 2
    e_psi = ((a - mu) / sigma) ** 2 - 1.0
    return mu + alpha * sigma ** 2 * (r - b) * e_mu, psi + alpha * (r - b) * e_psi


def gaussian_reinforce(trials=10000, alpha=0.02, mu0=0.0, sigma0=15.0, gamma_b=0.05, seed=0, snapshots=()):
    """连续动作的 REINFORCE：一次试一个角度，好于近期平均就把钟形往它挪、按需要变胖变瘦。
    用 ψ = ln σ 当参数，这样 σ 永远为正（Williams 1992 第 6 节脚注给的办法）。
    返回 (μ, σ, 快照 {试了多少次: (μ, σ)})。"""
    rng = random.Random(seed)
    mu, psi, b = mu0, math.log(sigma0), None
    snaps = {0: (mu, sigma0)}
    for n in range(1, trials + 1):
        a = rng.gauss(mu, math.exp(psi))
        r = joint_reward(a)
        if b is None:
            b = r
        mu, psi = gaussian_step(mu, psi, b, a, alpha)
        b += gamma_b * (r - b)  # 基线只用过去的奖励，不用这一次的
        if n in snapshots:
            snaps[n] = (mu, math.exp(psi))
    return mu, math.exp(psi), snaps


def random_policy_returns(n=20000, seed=123, max_steps=100):
    """均匀随机乱走 n 局，每局从起点算的折扣回报 G0。"""
    rng = random.Random(seed)
    H0 = [[0.0] * 4 for _ in NONTERM]
    out = []
    for _ in range(n):
        s, rs = S0, []
        for _ in range(max_steps):
            k = sample_action(probs(H0[s]), rng)
            j, r, done = T[s][k]
            rs.append(r)
            if done:
                break
            s = j
        G = 0.0
        for r in reversed(rs):
            G = r + GAMMA * G
        out.append(G)
    return np.array(out)


# ---------------------------------------------------------------- 主程序：打印并核对
if __name__ == "__main__":
    V_star, _ = value_iteration()
    J_star = V_star[START]
    print(f"V*(起点) = {J_star:.4f}")
    assert abs(J_star - 1.8098) < 1e-4
    assert abs(path_return(["下", "下", "下", "右", "右", "右"]) - J_star) < 1e-9

    # ---- A1. 随机乱走一局，成绩长什么样
    H0 = [[0.0] * 4 for _ in NONTERM]
    J0 = J(H0)
    G0s = random_policy_returns()
    share = float(np.mean(G0s < -8))
    print(f"均匀随机策略在起点的精确成绩 J = {J0:.4f}；乱走 20000 局：G0 均值 {G0s.mean():.3f}，"
          f"标准差 {G0s.std():.3f}，最低 {G0s.min():.3f}，最高 {G0s.max():.3f}，低于 −8 的占 {share:.1%}")
    assert abs(J0 - (-9.4839)) < 1e-4
    assert abs(G0s.mean() - (-9.468)) < 0.01 and abs(share - 0.913) < 0.005 and G0s.max() > 1.8

    # ---- A2. 手算一次离散更新：起点，四个方向各 25%，选了"下"，这一局共 14 步走进终点
    steps = 14
    G14 = sum(-(GAMMA ** t) for t in range(steps - 1)) + 10 * GAMMA ** (steps - 1)
    score = G14 - J0  # 比"平常水平"（基线）好多少
    alpha = 0.1
    p0 = probs(H0[S0])
    k = ACTION_NAMES.index("下")
    grad = [(1.0 if kk == k else 0.0) - p0[kk] for kk in range(4)]  # softmax 的"让动作 k 更可能的方向"
    H1 = [h + alpha * score * g for h, g in zip(H0[S0], grad)]
    p1 = probs(H1)
    print(f"14 步走进终点的回报 G = {G14:.4f}；基线 b = {J0:.4f}；G−b = {score:.4f}")
    print("更新量（偏好）", [round(alpha * score * g, 4) for g in grad], "→ 新偏好", [round(x, 4) for x in H1])
    print("新概率（上下左右）", [round(x, 4) for x in p1])
    assert abs(G14 - (-4.9163)) < 1e-4 and abs(score - 4.5676) < 1e-4
    assert abs(alpha * score * grad[k] - 0.3426) < 1e-4 and abs(alpha * score * grad[0] - (-0.1142)) < 1e-4
    assert abs(p1[k] - 0.3448) < 1e-4 and abs(p1[0] - 0.2184) < 1e-4
    # 如果这一局比平常差（比如落进坑里的那种，G = −10）：差 −0.516，"下"几乎不动
    p_bad = probs([h + alpha * (-10.0 - J0) * g for h, g in zip(H0[S0], grad)])
    print("若这一局是 −10 分（比平常只差 0.516）：'下'的概率变成", round(p_bad[k], 4))

    # 顺带一个巧合：折扣 0.9、步步 −1、坑 −10 的组合下，不论走多少步才掉进坑，这一局的回报都正好是 −10；
    # 一直撞墙原地不动（无限步），极限也是 −10。所以 −10 就是这座迷宫里"最差的成绩"。
    for steps_to_pit in range(3, 60):
        g_pit = sum(-(GAMMA ** t) for t in range(steps_to_pit - 1)) - 10 * GAMMA ** (steps_to_pit - 1)
        assert abs(g_pit - (-10.0)) < 1e-9
    assert abs(-1.0 / (1 - GAMMA) - (-10.0)) < 1e-9

    # ---- A3. 离散化连续动作会有多大
    ratio = 360 ** 7 / 4 ** 20
    print("每个关节切 360 份，7 个关节：", 360 ** 7, "种组合；对比 4^20 =", 4 ** 20, f"；是它的 {ratio:,.0f} 倍")
    assert 360 ** 7 == 783641640960000000 and 4 ** 20 == 1099511627776
    assert 7.1e5 < ratio < 7.2e5

    # ---- B. 连续动作：一个关节
    mu0, sigma0, a_s, alpha_g = 0.0, 15.0, 20.0, 0.02
    b0 = -((30 - mu0) ** 2 + sigma0 ** 2) / 900.0  # 初始钟形下，平均奖励的精确值
    r_s = joint_reward(a_s)
    mu1, psi1 = gaussian_step(mu0, math.log(sigma0), b0, a_s, alpha_g)
    print(f"高斯手算：b = {b0:.4f}，抽到 20°，r = {r_s:.4f}，r−b = {r_s - b0:.4f}；"
          f"μ 变成 {mu1:.4f}（挪 {mu1 - mu0:.4f}°），σ 变成 {math.exp(psi1):.4f}（变 {math.exp(psi1) - sigma0:+.4f}°）")
    assert abs(b0 - (-1.25)) < 1e-9 and abs(r_s - (-0.1111)) < 1e-4
    assert abs((mu1 - mu0) - 0.4556) < 1e-4 and abs(math.exp(psi1) - 15.2679) < 1e-3
    mu_f, sigma_f, snaps = gaussian_reinforce(seed=0, snapshots=(100, 300, 1000, 3000, 10000))
    print("seed 0 快照：", {k_: (round(v[0], 2), round(v[1], 2)) for k_, v in snaps.items()})
    assert abs(snaps[100][0] - 16.08) < 0.01 and abs(snaps[10000][0] - 28.82) < 0.01 and abs(snaps[10000][1] - 1.11) < 0.01
    ends = [gaussian_reinforce(seed=s) for s in range(100)]
    mus = np.array([e[0] for e in ends])
    sgs = np.array([e[1] for e in ends])
    n5, n2 = int(np.sum(np.abs(mus - 30) < 5)), int(np.sum(np.abs(mus - 30) < 2))
    print(f"100 次独立运行（各试 10000 个角度）：落在 30° 的 5° 以内 {n5} 次，2° 以内 {n2} 次；"
          f"μ 范围 [{mus.min():.1f}, {mus.max():.1f}]，σ 中位数 {np.median(sgs):.2f}")
    assert n5 == 98 and n2 == 51 and abs(mus.min() - 23.8) < 0.1 and abs(mus.max() - 29.2) < 0.1

    # ---- C. 迷宫：三种学法 × 几种步长（20 次独立运行，每次训练 3000 局，成绩 J 都是精确算出来的）
    if "--quick" in sys.argv:
        sys.exit(0)
    n_seeds, episodes = 20, 3000
    alphas = (0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0)
    table = {}
    for method in ("reinforce", "baseline", "actor_critic"):
        for alpha in alphas:
            finals, aucs, hits = [], [], []
            for seed in range(n_seeds):
                H, curve = train(method, alpha, episodes=episodes, seed=seed)
                ys = [y for _, y in curve]
                finals.append(ys[-1])
                aucs.append(float(np.mean(ys)))
                hits.append(next((x for x, y in curve if y >= 1.5), None))
            reached = [h for h in hits if h is not None]
            failed = sum(1 for f in finals if f < 0)
            table[(method, alpha)] = dict(auc=float(np.mean(aucs)), failed=failed, reached=len(reached),
                                          median=float(np.median(reached)) if reached else None,
                                          final=float(np.mean(finals)))
            print(f"{method:13s} α={alpha:<5} 末了成绩均值 {np.mean(finals):6.3f}｜学死（末了 < 0）{failed:2d}/{n_seeds}"
                  f"｜曲线下平均 {np.mean(aucs):6.3f}｜达到 1.5：{len(reached):2d}/{n_seeds} 次，中位局数 "
                  f"{np.median(reached) if reached else float('nan')}")
    best = {m: max(alphas, key=lambda a_: table[(m, a_)]["auc"]) for m in ("reinforce", "baseline", "actor_critic")}
    print("各方法在试过的步长里，曲线下平均最高的步长：", best)
    for m in best:
        t = table[(m, best[m])]
        print(f"  {m:13s} α={best[m]}：达到 1.5 的中位局数 {t['median']}，学死 {t['failed']}/{n_seeds}，末了成绩均值 {t['final']:.3f}")

    # ---- 把正文里引用的数字钉住
    assert best == {"reinforce": 0.02, "baseline": 0.2, "actor_critic": 1.0}
    assert table[("reinforce", 0.02)]["median"] == 925.0
    assert table[("baseline", 0.2)]["median"] == 100.0
    assert table[("actor_critic", 1.0)]["median"] == 50.0
    assert all(table[(m, best[m])]["reached"] == n_seeds and table[(m, best[m])]["failed"] == 0 for m in best)
    assert abs(table[("reinforce", 0.02)]["final"] - 1.727) < 1e-3
    assert abs(table[("baseline", 0.2)]["final"] - 1.803) < 1e-3
    assert abs(table[("actor_critic", 1.0)]["final"] - 1.809) < 1e-3
    # 步长放大以后"学死"的次数（末了成绩 < 0）
    assert [table[("reinforce", a)]["failed"] for a in alphas] == [0, 0, 3, 1, 11, 14, 16]
    assert [table[("baseline", a)]["failed"] for a in alphas] == [0, 0, 0, 0, 0, 1, 5]
    assert [table[("actor_critic", a)]["failed"] for a in alphas] == [0] * 7
    # ---- "学死"长什么样：REINFORCE，步长 0.2，20 次里学死的那些
    dead = []
    for seed in range(n_seeds):
        H, curve = train("reinforce", 0.2, episodes=3000, seed=seed)
        if curve[-1][1] < 0:
            p_start = probs(H[S0])
            dead.append((seed, max(p_start), ACTION_NAMES[p_start.index(max(p_start))], greedy_actions(H, 12)))
    print(f"REINFORCE α=0.2 学死 {len(dead)} 次，起点处最大的那个方向的概率与路线：")
    for d in dead:
        print("  seed", d[0], f"概率 {d[1]:.4f}", d[2], "".join(d[3]))
    assert len(dead) == 11
    assert all(d[1] > 0.99 for d in dead)  # 全都被推成了"几乎确定"的做法
    assert any(d[2] == "左" and set(d[3]) == {"左"} for d in dead)  # 有一次是起点一个劲儿往左撞墙
    print("全部断言通过")

