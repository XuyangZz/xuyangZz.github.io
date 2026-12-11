#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第 9 章用到的数字：GRPO 的"组内相对优势"怎么算，以及在迷宫里把第 7 章 PPO 的评论家换成它，会怎样。
所有正文里的算例数字都从这里算出来，并用 assert 钉住。

运行：uv run --with numpy python3 ch9_grpo_lite.py          （约几分钟）
迷宫和折扣与前面各章完全一致（maze_core.py）；softmax 策略、精确成绩 J 来自 ch6_policy_gradient.py；
"评论家版"直接用第 7 章的 ppo_train（每格一个学出来的基线，剪切 ε = 0.2，同一批用 10 次）。
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from ch6_policy_gradient import GAMMA, NONTERM, S0, T, J, probs, sample_action
from ch7_ppo_clip import EPS, ppo_train, softmax_rows, summarize


def group_advantage(rewards):
    """GRPO 的"组内相对优势"：同一个问题采样 G 个回答，每个回答的奖励减去全组平均，再除以全组标准差（这里用总体标准差）。
    全组奖励都一样时，标准差为 0，优势全是 0，这一组什么也教不了。"""
    r = np.asarray(rewards, dtype=float)
    sd = r.std()
    return (r - r.mean()) / sd if sd > 1e-12 else np.zeros_like(r)


def collect_group(H, n_ep, rng, max_steps=100):
    """用当前策略走 n_ep 局（一组，都从起点出发）。返回每一步的 (格子, 动作, 属于第几局)、每局从起点算的回报 G0，
    以及每局怎么结束的（'goal' 走进终点，'pit' 掉进坑，'cut' 走满 100 步还没出来）。"""
    S, A, E, G0, ends = [], [], [], [], []
    for e in range(n_ep):
        s, traj, end = S0, [], "cut"
        for _ in range(max_steps):
            k = sample_action(probs(H[s].tolist()), rng)
            j, r, done = T[s][k]
            traj.append((s, k, r))
            if done:
                end = "goal" if r > 0 else "pit"
                break
            s = j
        G = 0.0
        for (_, _, r_) in reversed(traj):
            G = r_ + GAMMA * G
        G0.append(G)
        ends.append(end)
        for s_, k_, _ in traj:
            S.append(s_)
            A.append(k_)
            E.append(e)
    return np.array(S), np.array(A), np.array(E), np.array(G0), ends


def grpo_train(alpha, K=10, clip_eps=EPS, episodes=3000, n_ep=10, seed=0, metric=None):
    """GRPO 的迷宫缩影：没有评论家。每一轮走 n_ep 局当作"同一个问题的一组回答"，
    每局的回报按全组标准化成优势，这一局的每一步共用这同一个优势（对应论文里的"结果监督"）。
    其余（概率比、剪切、同一批用 K 次）与第 7 章完全一样。返回 (H, 曲线)。"""
    rng = random.Random(seed)
    H = np.zeros((len(NONTERM), 4))
    metric = metric or J
    curve = [(0, metric(H.tolist()))]
    for it in range(1, episodes // n_ep + 1):
        S, A, E, G0, _ = collect_group(H, n_ep, rng)
        adv = group_advantage(G0)[E]
        pi_old = softmax_rows(H)[S, A]
        onehot = np.zeros((len(S), 4))
        onehot[np.arange(len(S)), A] = 1.0
        for _ in range(K):
            P = softmax_rows(H)
            r = P[S, A] / pi_old
            active = ~(((adv > 0) & (r > 1 + clip_eps)) | ((adv < 0) & (r < 1 - clip_eps)))
            grad = np.zeros_like(H)
            np.add.at(grad, S, (adv * r * active)[:, None] * (onehot - P[S]))
            H = H + alpha * grad
        curve.append((it * n_ep, metric(H.tolist())))
    return H, curve


if __name__ == "__main__":
    # ---- A. 组内相对优势怎么算：8 个回答，3 个对（奖励 1）、5 个错（奖励 0）
    rewards = [1, 0, 0, 1, 0, 0, 0, 1]
    adv = group_advantage(rewards)
    print("奖励", rewards, f"平均 {np.mean(rewards):.3f}，标准差 {np.std(rewards):.4f}")
    print("优势：对的", round(float(adv[0]), 3), "，错的", round(float(adv[1]), 3), "；全组优势之和", round(float(adv.sum()), 12))
    assert abs(np.mean(rewards) - 0.375) < 1e-12 and abs(np.std(rewards) - 0.4841) < 1e-4
    assert abs(adv[0] - 1.291) < 1e-3 and abs(adv[1] - (-0.775)) < 1e-3 and abs(adv.sum()) < 1e-9
    # 全对或全错：优势全是 0
    assert not group_advantage([1, 1, 1, 1, 1, 1, 1, 1]).any() and not group_advantage([0] * 8).any()
    print("全对或全错的一组：优势全是 0，没有任何信号")
    # 只有 1 个对：对的那个优势很大
    one = group_advantage([1, 0, 0, 0, 0, 0, 0, 0])
    print("8 个里只有 1 个对：对的优势", round(float(one[0]), 3), "，错的", round(float(one[1]), 3))
    assert abs(one[0] - 2.646) < 1e-3

    # ---- B. 迷宫里的一组：乱走 10 局，各自的回报与标准化后的优势
    rng = random.Random(0)
    H0 = np.zeros((len(NONTERM), 4))
    S, A, E, G0, ends = collect_group(H0, 10, rng)
    adv0 = group_advantage(G0)
    print("乱走 10 局的回报：", [round(float(g), 2) for g in G0])
    print("平均 %.3f，标准差 %.3f；标准化后的优势：" % (G0.mean(), G0.std()), [round(float(a), 2) for a in adv0])
    print("每局的步数：", [int(np.sum(E == e)) for e in range(10)])
    print("每局怎么结束的：", ends)
    assert ends.count("goal") == 4 and ends.count("pit") == 6
    assert all(abs(g - (-10.0)) < 1e-9 for g, e in zip(G0, ends) if e == "pit")  # 掉进坑的，回报正好 -10
    assert max(G0) < -6.6 and sorted(G0)[-2] < -9.5  # 只有一局走得快，其余都在 -9.5 以下
    assert [round(float(g), 2) for g in G0] == [-6.66, -10.0, -10.0, -9.59, -10.0, -9.93, -10.0, -9.92, -10.0, -10.0]
    assert abs(G0.mean() - (-9.612)) < 1e-3 and abs(G0.std() - 0.990) < 1e-3
    assert abs(adv0[0] - 2.98) < 0.01 and abs(adv0[1] - (-0.39)) < 0.01

    # ---- C. 迷宫：评论家版（第 7 章的 PPO）对比 GRPO 缩影（没有评论家）
    n_seeds = 20
    alphas = (0.005, 0.01, 0.02, 0.05, 0.1, 0.2)
    if "--quick" in sys.argv:
        n_seeds, alphas = 5, (0.01, 0.05)
    table = {}
    for name, fn in (("评论家版 PPO", lambda a, s: ppo_train(a, 10, EPS, seed=s)[1]),
                     ("GRPO 缩影（组内相对）", lambda a, s: grpo_train(a, seed=s)[1])):
        for alpha in alphas:
            curves = [fn(alpha, s) for s in range(n_seeds)]
            t = summarize(curves)
            table[(name, alpha)] = t
            print(f"{name:14s} α={alpha:<5} 末了成绩均值 {t['final']:6.3f}｜学死 {t['dead']:2d}/{n_seeds}｜"
                  f"达到 1.5：{t['reached']:2d}/{n_seeds}，中位局数 {t['median']}｜曲线下平均 {t['auc']:6.3f}")

    if "--quick" not in sys.argv:
        # ---- 把正文里引用的数字钉住（学死 = 末了成绩 < 0，学会 = 成绩 ≥ 1.5）
        c, g = "评论家版 PPO", "GRPO 缩影（组内相对）"
        assert table[(c, 0.02)]["median"] == 205.0 and table[(c, 0.02)]["dead"] == 0
        assert table[(c, 0.05)]["dead"] == 13
        assert table[(g, 0.1)]["median"] == 290.0 and table[(g, 0.1)]["dead"] == 0
        assert all(table[(g, a)]["dead"] == 0 for a in (0.005, 0.01, 0.02, 0.05, 0.1))
        assert table[(g, 0.2)]["dead"] == 6
        assert 1.40 < 290 / 205 < 1.42
        print("全部断言通过")
