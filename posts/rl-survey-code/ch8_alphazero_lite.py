#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第 8 章的小实验：把 AlphaGo Zero / AlphaZero 的"自我对弈 + 搜索 + 学习"循环，缩成一个井字棋版本。
和真的 AlphaZero 的差别：用一张表代替神经网络（井字棋一共只有 5,478 种局面），每步只搜 50 次而不是 800~1600 次。
循环本身一样：
    1. 搜索（MCTS，用 UCB = Q + U 选路，U 正比于先验 P/(1+N)）在当前"网络"的指导下，给出每一步的搜索概率 π；
    2. 双方都按 π 抽样落子，自己和自己下完一整盘，得到胜负 z；
    3. 把"网络"往 (π, z) 拉：策略 p 靠近 π，价值 v 靠近 z；
    4. 用新"网络"再搜、再下。
起点是完全随机的策略和全 0 的价值，只知道规则。

运行：uv run --with numpy python3 ch8_alphazero_lite.py          （约一两分钟）
"""
import math
import random

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
EMPTY = (0,) * 9


# ---------------------------------------------------------------- 规则（局面总是从"轮到走的人"的角度看：1 = 我的子，-1 = 对手的子）
def terminal_value(s):
    """已经结束就返回"轮到走的人"的得分（输 -1，平 0）；没结束返回 None。
    上一个走的人若连成线，留在盘上就是 -1，所以轮到走的人只可能输或平。"""
    for a, b, c in LINES:
        if s[a] == s[b] == s[c] == -1:
            return -1
    if 0 not in s:
        return 0
    return None


def legal_moves(s):
    return [i for i in range(9) if s[i] == 0]


def next_state(s, a):
    """我下在 a，然后换到对手的角度（符号翻转）。"""
    t = list(s)
    t[a] = 1
    return tuple(-x for x in t)


# ---------------------------------------------------------------- 精确解：极小极大（只用来当"完美对手"和量尺）
_minimax_cache = {}


def minimax(s):
    """轮到走的人，在双方都下得最好时的结果：赢 1，平 0，输 -1。"""
    if s in _minimax_cache:
        return _minimax_cache[s]
    tv = terminal_value(s)
    if tv is None:
        tv = max(-minimax(next_state(s, a)) for a in legal_moves(s))
    _minimax_cache[s] = tv
    return tv


def reachable_states():
    """从空盘按规则能走到的所有局面（含已分胜负的），以及不同的完整棋局数。"""
    seen, games = set(), 0
    stack = [EMPTY]
    seen.add(EMPTY)

    def count_games(s):
        tv = terminal_value(s)
        if tv is not None:
            return 1
        return sum(count_games(next_state(s, a)) for a in legal_moves(s))

    while stack:
        s = stack.pop()
        if terminal_value(s) is None:
            for a in legal_moves(s):
                t = next_state(s, a)
                if t not in seen:
                    seen.add(t)
                    stack.append(t)
    return len(seen), count_games(EMPTY)


# ---------------------------------------------------------------- 表格版"网络"：每个局面一组策略偏好 + 一个价值
class Net:
    def __init__(self):
        self.logits = {}  # 局面 -> 9 个偏好
        self.v = {}  # 局面 -> 价值（轮到走的人的预期得分）

    def predict(self, s):
        legal = legal_moves(s)
        lg = self.logits.get(s)
        if lg is None:
            p = {a: 1.0 / len(legal) for a in legal}
        else:
            m = max(lg[a] for a in legal)
            e = {a: math.exp(lg[a] - m) for a in legal}
            z = sum(e.values())
            p = {a: e[a] / z for a in legal}
        return p, self.v.get(s, 0.0)

    def train_on(self, s, pi, z, lr_p=0.5, lr_v=0.3):
        """把 (p, v) 往 (π, z) 拉一步：策略的交叉熵梯度是 p − π，价值的平方误差梯度是 v − z。"""
        p, v = self.predict(s)
        lg = self.logits.setdefault(s, [0.0] * 9)
        for a in legal_moves(s):
            lg[a] += lr_p * (pi.get(a, 0.0) - p[a])
        self.v[s] = v + lr_v * (z - v)


# ---------------------------------------------------------------- 蒙特卡洛树搜索（AlphaZero 式）
def mcts(net, root, n_sims, rng, c_puct=1.5, noise=0.0, dir_alpha=1.0):
    """返回根局面处每个合法动作的访问次数 {a: N}。noise > 0 时给根的先验混入狄利克雷噪声（只在自我对弈时用，保证每步都有机会被试到）。"""
    tree = {}

    def expand(s, add_noise=False):
        p, v = net.predict(s)
        if add_noise and noise > 0:
            g = {a: rng.gammavariate(dir_alpha, 1.0) for a in p}
            tot = sum(g.values())
            p = {a: (1 - noise) * p[a] + noise * g[a] / tot for a in p}
        tree[s] = {"P": p, "N": {a: 0 for a in p}, "W": {a: 0.0 for a in p}}
        return v

    expand(root, add_noise=True)
    for _ in range(n_sims):
        s, path = root, []
        while True:
            tv = terminal_value(s)
            if tv is not None:
                v = tv
                break
            node = tree.get(s)
            if node is None:
                v = expand(s)
                break
            total = math.sqrt(sum(node["N"].values()) + 1.0)
            best = max(node["P"], key=lambda a: (node["W"][a] / node["N"][a] if node["N"][a] else 0.0)
                       + c_puct * node["P"][a] * total / (1 + node["N"][a]))
            path.append((node, best))
            s = next_state(s, best)
        for node, a in reversed(path):
            v = -v  # 往上一层，换成上一层那个人的角度
            node["N"][a] += 1
            node["W"][a] += v
    return dict(tree[root]["N"])


def visits_to_pi(visits, tau):
    if tau <= 1e-6:
        best = max(visits.values())
        top = [a for a, n in visits.items() if n == best]
        return {a: (1.0 / len(top) if a in top else 0.0) for a in visits}
    w = {a: n ** (1.0 / tau) for a, n in visits.items()}
    tot = sum(w.values())
    return {a: x / tot for a, x in w.items()}


def sample(pi, rng):
    u, c = rng.random(), 0.0
    for a, p in pi.items():
        c += p
        if u <= c:
            return a
    return a


# ---------------------------------------------------------------- 一盘自我对弈 + 训练
def self_play_game(net, n_sims, rng, tau_plies=4, use_search=True):
    """自己和自己下一盘。返回 [(局面, π, z)]。use_search=False 时不搜索，直接按网络的策略 p 落子，π 记成实际走的那一步（one-hot）。"""
    s, hist = EMPTY, []
    while terminal_value(s) is None:
        if use_search:
            visits = mcts(net, s, n_sims, rng, noise=0.25)
            pi = visits_to_pi(visits, 1.0 if len(hist) < tau_plies else 0.0)
            a = sample(pi, rng)
        else:
            p, _ = net.predict(s)
            a = sample(p, rng)
            pi = {x: (1.0 if x == a else 0.0) for x in p}
        hist.append((s, pi))
        s = next_state(s, a)
    tv = terminal_value(s)
    T = len(hist)
    return [(st, pi, tv * (-1) ** (T - t)) for t, (st, pi) in enumerate(hist)]


def train_round(net, n_games, n_sims, rng, use_search=True):
    for _ in range(n_games):
        for s, pi, z in self_play_game(net, n_sims, rng, use_search=use_search):
            if use_search:
                net.train_on(s, pi, z)
            else:
                # 没有搜索：只能用"谁赢了"去推动策略（REINFORCE 式：赢了的走法更可能，输了的更不可能）
                p, v = net.predict(s)
                lg = net.logits.setdefault(s, [0.0] * 9)
                a = max(pi, key=pi.get)
                for x in legal_moves(s):
                    lg[x] += 0.5 * z * ((1.0 if x == a else 0.0) - p[x])
                net.v[s] = v + 0.3 * (z - v)


# ---------------------------------------------------------------- 评估
def move_by_search(net, s, n_sims, rng):
    return max((v, rng.random(), a) for a, v in mcts(net, s, n_sims, rng, noise=0.0).items())[2]


def move_by_policy(net, s, rng):
    p, _ = net.predict(s)
    return max((v, rng.random(), a) for a, v in p.items())[2]


def perfect_move(s, rng):
    best = max(-minimax(next_state(s, a)) for a in legal_moves(s))
    return rng.choice([a for a in legal_moves(s) if -minimax(next_state(s, a)) == best])


def random_move(s, rng):
    return rng.choice(legal_moves(s))


def play(first_fn, second_fn):
    """first_fn 先走。返回先走的人的结果 +1/0/-1。"""
    s, fns, turn = EMPTY, (first_fn, second_fn), 0
    while True:
        tv = terminal_value(s)
        if tv is not None:
            # tv 是"轮到走的人"的得分；轮到的是 turn 号选手
            return tv if turn == 0 else -tv
        a = fns[turn](s)
        s = next_state(s, a)
        turn = 1 - turn


def evaluate(agent_fn, opp_fn, n_games):
    """agent 先后手各一半。返回 (胜, 平, 负)。"""
    w = d = l = 0
    for g in range(n_games):
        r = play(agent_fn, opp_fn) if g % 2 == 0 else -play(opp_fn, agent_fn)
        w += r == 1
        d += r == 0
        l += r == -1
    return w, d, l


def run_experiment(n_seeds=20, checkpoints=(0, 100, 300, 1000, 2000, 4000), n_sims=50, n_eval=100):
    """四种"选手"，每个检查点都和完美对手各下 n_eval 盘（先后手各一半），记输了几盘：
      az_search   带搜索的自我对弈训练出的"网络"，下棋时也搜索（50 次）
      az_policy   同一张"网络"，下棋时不搜索，直接挑概率最大的
      ns_policy   没有搜索的自我对弈（只靠最后的胜负推动策略）训练出的"网络"，不搜索
      ns_search   同上的"网络"，下棋时搜索
    另外：az_policy 在最后一个检查点对随机对手 200 盘输几盘，以及表里记下的局面数。"""
    out = {k: [] for k in ("az_search", "az_policy", "ns_policy", "ns_search")}
    extra = {"az_policy_vs_random_losses": [], "az_table_size": []}
    for seed in range(n_seeds):
        rng = random.Random(1000 + seed)
        for variant in ("az", "ns"):
            net, done = Net(), 0
            row_search, row_policy = [], []
            for cp in checkpoints:
                train_round(net, cp - done, n_sims, rng, use_search=(variant == "az"))
                done = cp
                f_search = lambda s: move_by_search(net, s, n_sims, rng)
                f_policy = lambda s: move_by_policy(net, s, rng)
                f_perfect = lambda s: perfect_move(s, rng)
                row_search.append(evaluate(f_search, f_perfect, n_eval)[2])
                row_policy.append(evaluate(f_policy, f_perfect, n_eval)[2])
            out[variant + "_search"].append(row_search)
            out[variant + "_policy"].append(row_policy)
            if variant == "az":
                extra["az_policy_vs_random_losses"].append(evaluate(lambda s: move_by_policy(net, s, rng),
                                                                   lambda s: random_move(s, rng), 200)[2])
                extra["az_table_size"].append(len(net.v))
    return out, extra


if __name__ == "__main__":
    import json
    import os
    import statistics

    n_states, n_games = reachable_states()
    print(f"井字棋：按规则能走到 {n_states} 种局面，共 {n_games} 种不同的完整棋局；完美下法的结果：{minimax(EMPTY)}（0 = 平局）")
    assert n_states == 5478 and n_games == 255168 and minimax(EMPTY) == 0
    # 对比：围棋棋盘 361 个点，每点黑、白、空三种状态，不管合不合法，摆法也有 3^361 种
    print(f"围棋 19×19：3^361 ≈ 10^{math.log10(3 ** 361):.1f} 种摆法（含不合法的）")
    assert 172 < math.log10(3 ** 361) < 173

    checkpoints = (0, 100, 300, 1000, 2000, 4000)
    out, extra = run_experiment(checkpoints=checkpoints)
    means = {k: [sum(col) / len(col) for col in zip(*rows)] for k, rows in out.items()}
    for k, m in means.items():
        print(f"{k:10s} 每 100 盘输给完美对手的盘数（20 个种子平均）：", dict(zip(checkpoints, [round(x, 1) for x in m])))
    print("带搜索训练、不搜索下棋，对随机对手 200 盘输 %.1f 盘（平均）；表里记了 %.1f 个局面（中位数，共 %d 种）"
          % (sum(extra["az_policy_vs_random_losses"]) / len(extra["az_policy_vs_random_losses"]),
             statistics.median(extra["az_table_size"]), n_states))
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "ch8_curves.json"), "w", encoding="utf-8") as f:
        json.dump({"checkpoints": checkpoints, "means": means, "n_seeds": len(out["az_search"])}, f, ensure_ascii=False)
    # ---- 把正文里引用的数字钉住
    exp = {"az_search": [50.3, 35.2, 22.6, 5.8, 2.9, 1.4], "az_policy": [87.0, 65.3, 43.9, 13.6, 6.4, 4.8],
           "ns_policy": [88.0, 88.8, 79.8, 73.5, 67.2, 64.4], "ns_search": [51.2, 36.0, 33.1, 28.4, 26.4, 22.4]}
    for k, v in exp.items():
        assert [round(x, 1) for x in means[k]] == v, (k, means[k])
    assert abs(sum(extra["az_policy_vs_random_losses"]) / len(extra["az_policy_vs_random_losses"]) - 18.0) < 0.05
    assert 1885 <= statistics.median(extra["az_table_size"]) < 1886  # 20 个数的中位数是中间两个的平均，可能是 1885.5
    print("全部断言通过")
