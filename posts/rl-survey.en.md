---
title: One Maze, Eight Problems
date: 2026-12-11
---
# One Maze, Eight Problems

**How eight classic reinforcement learning algorithms were each forced into existence**

> The programs behind all the numbers in this article are in my repository: [github.com/XuyangZz/xuyangZz.github.io/tree/master/posts/rl-survey-code](https://github.com/XuyangZz/xuyangZz.github.io/tree/master/posts/rl-survey-code)



## Abstract

The problem reinforcement learning sets out to solve is this: learning to make a chain of decisions when there is no answer key, only scores that arrive late. This article follows a single small 4×4 maze from start to finish. Each chapter changes just one condition of the maze so that the previous chapter's method stops working, which brings in the next algorithm: dynamic programming, temporal difference learning, Q-learning, DQN, policy gradients and Actor-Critic, TRPO and PPO, AlphaGo Zero and AlphaZero, and RLHF and GRPO. For each algorithm we go back to the situation its authors faced and use papers, doctoral theses and textbooks to explain where they were stuck and how they found the way out. The worked numbers in the text all come from small, runnable Python experiments covering the maze, cliff walking and tic-tac-toe. Speaking as an artificial intelligence student, I end by placing the eight algorithms into language model post-training, quadruped robots, mathematical proof and language models that can search, to see where each stands today, and I hold a contest in the maze: in this small maze, the Q-learning of 1989 is no slower than the PPO of 2017. The later algorithms came to deal with conditions the maze does not have. The article draws out three thorny problems that keep returning across the eight turning points: who gets the credit, whether to try a new road or keep to the old one, and not knowing the map. It also names three things that are still unsolved: where rewards come from, where rules come from, and whether training is stable.

**Keywords**: reinforcement learning; dynamic programming; temporal difference; Q-learning; policy gradient; PPO; AlphaZero; GRPO


## Contents

- Prologue: A machine that learns by trial and error
- Chapter 1: What is reinforcement learning actually doing?
- Chapter 2: Dynamic programming: with a map in hand, what is the cheapest way?
- Chapter 3: Temporal difference: the map is gone, can we learn as we walk?
- Chapter 4: Q-learning: learning which way to go without knowing the map
- Chapter 5: DQN: the maze becomes a photograph
- Chapter 6: Policy gradients: stop scoring actions and learn how to move
- Chapter 7: TRPO and PPO: how big a step is safe?
- Chapter 8: AlphaGo Zero and AlphaZero: being your own teacher
- Chapter 9: RLHF and GRPO: when the reward is hard to spell out
- Chapter 10: Where the eight algorithms stand in AI today
- Chapter 11: Looking back: stuck eight times, three thorny problems
- References
- Appendix A: The maze and the symbols
- Appendix B: List of experiment scripts

## Prologue: A machine that learns by trial and error

In March 2025, the highest prize in computing, the Turing Award, went to Andrew Barto and Richard Sutton. The gist of the citation: they laid the conceptual and algorithmic foundations of reinforcement learning[1].

Reinforcement learning sounds very specialized, but we all did it as children: learning to ride a bicycle. Nobody gave us an answer key telling us how many degrees to turn the handlebars each second. We fell, it hurt, and next time we tried a different posture. Now and then we rode steadily, felt a jolt of joy, and remembered that feeling. Try, get a score, adjust, try again.

The comparison is off in one place: we have bodily instincts, and someone holding on behind us. A robot starts with nothing. Even "falling hurts" has to be told to it with a number.

This report is about how this study of trial and error grew, step by step, into what it is today. It starts with a math problem from the 1950s, passes through game-playing programs, neural networks that play video games and AlphaGo beating the world champion at Go, and arrives at the training methods that now teach large models to reason step by step.

Rather than memorizing algorithms by date, we will read them another way: by letting a little robot walk a maze. In each chapter the maze changes in just one place, the previous method stops working, and only then does the next algorithm take the stage. We will find that no algorithm appeared out of thin air. Each was forced out by a concrete problem.


## Chapter 1: What is reinforcement learning actually doing?

Set the algorithms aside for now. Imagine we put a robot into the maze below, turn around and walk away:

```
S . . .
. # . .
. . . X
. . . G
```

S is the start, G is the goal, # is a wall and X is a pit. At each step the robot can move one square up, down, left or right. If it hits a wall or the border, it stays where it is and still loses a point. Each step costs 1 point, reaching G earns 10, and falling into X costs 10. Reaching G or X ends the episode.

![Figure 1. The 4×4 maze used throughout](../images/F2-迷宫.png)

At the start the robot knows nothing: not where the walls are, not where the pit is, not even what "goal" means. It knows only three things: where it is standing now (the **state**), which ways it can move on this step (the **actions**), and that after each step someone will tell it how many points it got (the **reward**). Figure 2 draws this back and forth: the robot (in academic terms, the **agent**) takes an action, and the maze (the **environment**) returns a new state and a reward.

![Figure 2. The back and forth between agent and environment](../images/F1-机器人与迷宫.png)

Here is the trouble: nobody tells it which way to go.

We might ask: isn't teaching a child to read just a matter of giving them a pile of correct answers? There are none here. No step in the maze has a standard answer, only a score, and it often comes very late. The robot may lose points five steps in a row and see +10 only on the sixth. How is it to know which of the first five steps was the right one?

This is the problem reinforcement learning has to solve: **learning a chain of decisions when there is no answer key, only delayed scores.**


### What is a route worth?

The shortest way is down, down, down, right, right, right, 6 steps: each of the first 5 costs −1, and the last walks into the goal for +10. Adding straight up gives 5 points, but that is not how we add.

The reason is plain: 10 dollars tomorrow is not worth as much as 10 dollars today. In the same way, the later a score arrives, the less it is worth. We set a rule that each step later, a score is cut to nine tenths: step 1 counts as it is, step 2 is multiplied by 0.9, step 3 by 0.9 squared, and so on. This 0.9 is written γ. Counted this way, the total for the shortest route is:

−1 − 0.9 − 0.81 − 0.729 − 0.6561 + 5.9049 = **1.8098**[Experiment 1]

The last number, 5.9049, is the goal's 10 points times 0.9 to the 5th power. This total is called the **return**. Two other routes: bumping into the border once on the way, which adds a step, drops the return to 0.63; walking headfirst into the pit gives −10. Discounting has another benefit: it pushes the robot toward short roads. Of two routes that both reach the goal, the one that arrives later is penalized harder.


### What the robot really has to learn

Now the goal can be stated: **make the return as high as possible.** The robot's rule of conduct is called its **policy**: which way to go from each square. A lookup table from squares to directions is a policy. Learning means making that table better and better.

One more word will be needed all the way to the end: **value**. Stand on a square and keep walking by some rule from then on; the return you can collect is the value of that square. The value of the start, along the shortest route, is the 1.81 we just computed. Think of it as what the square is worth. Every algorithm that follows is really answering the same question: how to estimate the worth of each square accurately.


### Three thorny problems

No map, no answers, only delayed scores: this is hard in three places, and every later chapter runs into them.

First, **who gets the credit**. The robot walks six steps before it gets +10. Which of the first five were right? In 1961, Minsky singled this out and called it the "credit assignment problem"[2].

Second, **try a new road or keep to the old one**. We know there is a decent restaurant downstairs. Should we try the one we have never eaten at? The robot is in the same spot: the old road already earns 1.8 points, while an untried one might earn more, or might drop straight into the pit. This is the dilemma of exploration and exploitation.

Third, **not knowing the map**. The robot does not know in advance where the walls and the pit are, let alone what a step will lead to. It can only feel out the rules as it walks.


### The road ahead

The maze changes eight times. Each change breaks the previous chapter's method and brings in the next algorithm:

Map in hand (dynamic programming) → map gone (temporal difference) → want to know which way to go from each square (Q-learning) → the maze becomes a photo (DQN) → actions become continuous (policy gradients) → one wrong step means a fall (PPO) → an opponent moves too (AlphaZero) → the reward is hard to spell out (GRPO).

**Summary.** Reinforcement learning studies this: a machine with no answer key to consult has only the score it gets after each step, the score often arrives late, and from these scores it must learn a chain of decisions about how to move. It is hard in three places: who gets the credit, trying a new road or keeping to the old, and not knowing the map. In the eight chapters on algorithms that follow, these three problems come back again and again in new forms.


## Chapter 2: Dynamic programming: with a map in hand, what is the cheapest way?

**Stuck.** Start with the simplest case: the robot has been given a complete map. Where the walls are, where the pit is and where each step leads are all clear. Only one question is left: which way gives the highest return?

The most honest method is to list every route and score them one by one. But the number of routes grows extremely fast. With 4 directions per step, 20 steps give 4 to the 20th power, about 1.1 trillion routes. And this is only a small 4×4 maze.

We might ask: for a maze, why not just find the shortest path? True, this maze is so simple that a shortest-path algorithm is enough. But make the rules slightly more complex, say each step has a 10% chance of slipping sideways, and shortest-path algorithms no longer work. What we want is a more general method.


### 1950, the RAND Corporation

The person who found it was Richard Bellman. In his late-life memoir, he says that in the fall of 1950 he was at RAND, and his first task was to find a name for "multistage decision" problems[3]. RAND was then employed by the US Air Force, and he felt the Secretary of Defense had a near-pathological dislike of the word "research", to say nothing of "mathematical". So he chose the thoroughly inoffensive-sounding name "dynamic programming"[3]. The story should be discounted somewhat: it has been pointed out that Bellman already used the term in a 1952 paper, while that Secretary only took office in 1953, so the dates do not match[3]. We treat it only as "his own account".


### How he thought about it

The three steps below are our reconstruction from the later Bellman equation. **One can imagine** he reasoned this way; they are not his words.

Step one. Standing on a square and wanting the best route, once this step is chosen, the rest of the route must also be "the best route from the new position". Otherwise, swapping in a better way for the remainder would raise the total further.

Step two. So the best of the whole route splits into two pieces: the score of this step, plus the best value of the next square.

Step three. The value of each square depends only on the values of neighboring squares. Since they depend on one another, we can compute them over and over until the numbers stop changing.

The textbook records this history as follows: in the mid-1950s, Bellman and others extended the theory of Hamilton and Jacobi, using "state" and "value function" to write a functional equation, later called the Bellman equation; in 1957 he introduced the "Markov decision process" with randomness; in 1960 Howard gave policy iteration[2].


### Value iteration

The formula is a single line:


　　`V(s) = max [ r + γ·V(s′) ]`

It means: what is this square worth? Pick the best direction, adding "the score for taking this step" to "the value of the next square" (cut to nine tenths).

How is it used? First label every square 0, then do the same thing repeatedly: for each square, try all four directions, pick the best and take the result as the square's new value. One pass over all squares is a sweep. Repeating sweep after sweep this way is called **value iteration**. Figure 3 shows the first few sweeps:

![Figure 3. Value iteration: numbers spread outward from the goal](../images/F3-值迭代.png)

- **Sweep 1**: only the square next to the goal changes, since one step earns +10; every other square loses 1 point for a step, so all are −1.
- **Sweep 2**: the news travels one ring out from the goal. The two squares next to it become 8, that is, −1 + 0.9×10.
- **Sweep 3**: one ring further, 6.2 appears.
- **Sweep 6**: the start gets its number too, 1.81, and further sweeps change nothing[Experiment 1].

The start's 1.81 is exactly the return of the shortest route in Chapter 1. If every square picks the direction with the highest value, the best way comes out.

How much computing was that? There are 13 walkable squares, each trying 4 directions, 52 operations per sweep and 7 sweeps (the 7th only confirms nothing changed), 364 small operations in all, against 1.1 trillion routes[Experiment 1]. The textbook puts it more generally: the time dynamic programming takes to find an optimal policy grows only polynomially with the number of states and actions, while the number of possible policies is exponential, so it is exponentially faster than searching all policies directly[2].


### What it left behind

Dynamic programming needs two things first. One, we must have the map: where each action from each square leads and what it scores must be known in advance. Two, every sweep has to go over all the squares. That is fine with few squares, but with many, such as a board game or an image, the count explodes. Bellman himself called this the "curse of dimensionality"[2]. The textbook adds a fair remark, though: the difficulty belongs to the problem and is not dynamic programming's fault; compared with other methods, it actually holds up best[2].

There is another interesting fact: for a long time this method had nothing to do with "learning". The textbook's explanation is that people then saw it as offline computation that depends on an accurate model, and the most basic algorithm computes from the end backward, so it was hard to see how it could connect with "learning while walking"[2].

**Summary.** With a complete map, the worth of every square can be computed: it equals the score of the best next step plus the discounted worth of the next square. Starting from the goal and working outward sweep by sweep, after 6 sweeps the worth of every square in the maze is clear, and so is which way to go.

In real life, though, nobody hands the robot a map. What if the map is gone?


## Chapter 3: Temporal difference: the map is gone, can we learn as we walk?

**Stuck.** Now the map has been taken away. The robot knows only which square it is on. With each step it gets a score and arrives at the next square. It does not know where the walls are or what a step will lead to.

At this point it wants to work out one thing first: how much is each square actually worth? Never mind which way to go; ask only this. This is called **prediction**.

The most direct way: finish a whole episode, look back at how much return it earned, and credit that number to every square along the way; walk several more episodes and average, and you have the value of each square. This is the Monte Carlo method. There is nothing wrong with it, but it has two annoyances. First, learning has to wait until the episode ends, and if episodes are long, the robot holds on for a long time. Second, luck plays too big a part: from the same square, one episode luckily gets +10 and the next steps straight into the pit; every step along the way is "punished by association" with that one outcome, and credit and blame get muddled.


### 1988, a weather forecaster

The person who proposed a new method was Richard Sutton. In 1988, at GTE Laboratories in the US, he published a paper that has since been cited countless times[4]. His starting point was a weather forecaster.

Suppose a forecaster has to predict every day whether it will rain this Saturday. On Monday they say 50%, and on Tuesday they revise to 75%. The traditional approach: wait until Saturday, see whether it rains, then go back and nudge every prediction from Monday to Friday toward the real result. Sutton asked: why wait? On Tuesday you know more than on Monday, and Tuesday's prediction is closer to the truth, so just move Monday's prediction toward Tuesday's. That way you can learn today, without holding out until Saturday or writing down a week of predictions[4]. This method is called **temporal difference** (TD) learning: use the guess at the next step to correct the guess at this one.

He also pointed out that he did not invent the idea. Samuel's checkers program of 1959 already adjusted the evaluation of an earlier position using the difference between the evaluations of successive positions; Holland's bucket brigade did the same. But these methods had only ever been parts inside large systems, nobody had studied them on their own, and nobody could say why they worked. What Sutton did was pull the method out and study it as a general way of predicting, which is what made it possible to prove theorems[4].


### How he thought about it

He had to answer a question that sounds counterintuitive: why should teaching one prediction with another "not necessarily accurate" prediction be better than teaching it with the "real result"?

He gave a board game example. There is a position we have long known to be bad: it loses nine times out of ten. Today we meet a new position, and after a few moves it enters that bad position, and this time we happen to win. How should the new position be scored? By "look at the final result", it is linked to a win and scores high; by TD, it leads to a bad position, so it too should be a bad position. Sutton held that the second is more correct: the old evaluation of the bad position is less disturbed by later luck than the single outcome of this game[4]. He was also honest: the example does not prove TD is always better. If the old evaluation is wrong, TD goes wrong along with it[4].


### The algorithm itself

Back to the maze. Say the robot stands on a square and guesses it is worth 5. It takes a step, gets −1 and arrives at a new square that it guesses is worth 8. Then the new estimate for the original square is −1 + 0.9×8 = 6.2, which is 1.2 above the earlier 5. We do not jump straight to 6.2; we go only half way. How far we go is called the **step size** (also the learning rate), written α. Here α = 0.5: 5 + 0.5×1.2 = 5.6.

As a formula:


　　`V(s) ← V(s) + α·[ r + γ·V(s′) − V(s) ]`

It means: new guess = old guess + a small step × (new estimate after one step − old guess). It differs from "look at the final result" in only one place: the final result is replaced by "the estimate of the next square"[4].

We might ask: is TD really faster? Sutton's paper ran a corridor experiment, and the textbook later used a five-square version[2]. We reran it with the textbook's setup: flatten the maze into a corridor of 5 squares, start the robot in the middle, move left or right at random each step, and give 1 point for leaving the right end and 0 for leaving the left. Figure 4 shows the result: TD's error always fell faster than "wait for the end, then go back and fix". After a full 100 episodes, the best TD error was about 0.04 and the best of the other method about 0.08[Experiment 1].

![Figure 4. Error of TD versus "fix after the episode ends" on a 5-square corridor](../images/F4-TD对比MC.png)

TD's most famous real outing is Tesauro's backgammon program TD-Gammon: a neural network played against itself, learned from nothing but the final win or loss plus TD, reached a level close to world-class players and even led human experts to change their opening habits. The author himself said he built it not to win games but to test whether TD could really be put to use[5].


### What it left behind

TD gave the robot a skill: with no map and without waiting for the end, it estimates what each square is worth, step by step. But accurate values are not enough for it to act. To decide which way to go, it needs to know which square "going right" leads to, and that again takes a map.

What to do? Instead of scoring squares, score "square plus direction" directly: on this square, how much is going right worth, how much is going down worth. Then choosing a direction only takes comparing numbers.

**Summary.** What temporal difference does: without waiting for the episode to end, after every step it uses the new estimate from the next step to correct the old estimate of this one. That way it can learn without a map, with no need to hold out until the end or to record the whole episode's outcome.


## Chapter 4: Q-learning: learning which way to go without knowing the map

**Stuck.** The last chapter left a hole: temporal difference can estimate the value of each square accurately, but to decide which way to go, the robot still needs to know which square "going right" leads to, and that again needs a map.

So ask differently: do not score the square; score the square together with a direction. How much is going right from this square worth, and how much is going down? Then choosing a direction only takes comparing numbers. This score is called the **action value**, usually written with the letter Q. The maze has 13 walkable squares with 4 directions each, 52 Q values in all, which fit in one table. One question remains: without a map, where do these 52 numbers come from?


### 1989, Cambridge

The person who answered it was Chris Watkins. In May 1989 he submitted his doctoral thesis, "Learning from Delayed Rewards", at King's College, Cambridge[6]. Interestingly, he did not start from artificial intelligence. In the acknowledgments he thanks his supervisor Richard Young, a behavioral ecologist who studied animal foraging, Alex Kacelnik, and Sutton, who had sent him technical reports. In the introduction he writes that this kind of learning by reward and punishment had long been neglected in cognitive science, and that he had not seen a single animal learning paper published in the mainstream AI literature[6].


### How he thought about it

His question came from animals. Behavioral ecologists used dynamic programming to work out how an animal should act "optimally". Watkins asked: animals have no such calculator, so how do they learn optimal behavior from experience[6]? His line of thought had roughly four steps.

**Step one: you need to learn optimal behavior, but you need not always follow it.** Learning a skill often happens while we are not doing it very well: a bird learning to forage efficiently will inevitably forage inefficiently while learning; to learn, you have to make mistakes[6]. For the robot: what it learns is "the best way to walk", while the way it actually walks may include plenty of random moves. Learning and walking can be two different things. This is the seed of what was later called **off-policy** learning.

**Step two: dynamic programming can compute the optimum, but animals cannot do that computation.** It needs a complete model. Just the table of "in which state, doing which action, leads to which state" takes as many numbers as the number of states squared times the number of actions. Besides, no model can describe the world completely. To find out, you have to try for yourself and see how much return each case brings in the end[6].

**Step three: then build no model at all.** He called this "primitive learning": the robot does not estimate a map; the experiences it actually goes through stand in for the map. In his words, this is "incremental, Monte Carlo dynamic programming", and it is the main result of the whole thesis[6].

**Step four: what gets learned is Q.** After each step, use the fresh experience to push that Q entry a small step forward[6].


### The algorithm itself

The formula is:


　　`Q(s,a) ← Q(s,a) + α·[ r + γ·max Q(s′,a′) − Q(s,a) ]`

It means: move the score of "going this way from this square" a small step toward "the score actually received plus the score of the best direction on the next square (discounted)".

It differs from the last chapter in only one place: there we looked at "the value of the next square", and here we look at "the Q of the best direction on the next square". That max is what makes it learn "the best way to walk" rather than "the way I actually walked". Watkins wrote that the method does not prescribe how actions are chosen: the robot may walk however it likes, as long as every direction on every square is tried many times[6].

Work it by hand in the maze, with α = 0.5 and all Q starting at 0. The robot walks (3,1), (3,2), goal in two episodes running. In episode one, the step into the goal makes Q = 0 + 0.5×(10 − 0) = 5. The step before, (3,1)→(3,2), happened earlier, when the Q at (3,2) was still 0, so it only gets −1 and its Q becomes −0.5. In episode two, when the earlier step is taken again, (3,2) is already 5, so the target is −1 + 0.9×5 = 3.5 and Q rises from −0.5 to 1.5; the step into the goal rises from 5 to 7.5[Experiment 1][Experiment 2]. Good news travels back only one square per episode.

We might ask: without a map, is walking a few more episodes enough? Let it try in the maze by itself with ε = 0.2: at each step, choose the current best direction 80% of the time and a random one 20% of the time. This is called **ε-greedy**. By episode 3,600, all 52 Q values are within 0.01 of the answers dynamic programming computed in Chapter 2; after a full 20,000 episodes, the difference is 0 to four decimal places. Following the learned Q gives down, down, down, right, right, right, exactly the same as dynamic programming[Experiment 1][Experiment 2]. With a map, dynamic programming needed 364 small operations; without one, the price is actually walking several thousand episodes.


### Learning and walking are not the same thing

The textbook has an example devoted to this[2]. The top half of Figure 5 is a 4×12 field: start at the bottom left, goal at the bottom right, and the whole row between them is a cliff. Each step costs −1; falling off the cliff costs −100 and sends you back to the start. The robot moves at random 10% of the time.

![Figure 5. Cliff walking. Top: the routes learned by Q-learning and Sarsa. Bottom: performance while learning](../images/F5-悬崖行走.png)

Q-learning learns the 13-step route that hugs the edge of the cliff. It really is the shortest, and it found it in every one of 100 runs[Experiment 1][Experiment 2]. But because its own walking is random 10% of the time, random moves along the edge inevitably send it over, so while learning, it averages only −50.0 points per episode. Another method is called **Sarsa**: when updating, it uses "the direction actually chosen this time" for the next square instead of "the best direction", honestly counting in its own random moves. It learns a 17-step route that detours along the top row, which is much safer: its average while learning is −27.1, losing nearly half as many points[Experiment 1][Experiment 2]. The textbook adds: if the probability of random moves is slowly lowered to 0, both methods end up learning the optimal route[2].

This is the benefit of off-policy learning, and also its price: even while walking very messily, it can learn "the best way to walk". In the next chapter we will see that exactly this makes a key technique possible.


### What it left behind

Watkins was already cautious in 1989. He proved only the most basic version: tabular, updating one step at a time. For more general variants he could not prove they always work, and he worried that a slight error in Q could make the policy jump and cause instability[6]. In 1992, he and Dayan made the convergence proof rigorous[2].

But a bigger problem was in plain sight: the Q table. The maze's 52 numbers fit. But what if the robot sees not "which row and column" but a photograph?

**Summary.** Q-learning does not score squares; it scores "square plus direction". After each step, it moves that entry's score a small step toward "the score from this step plus the score of the best direction on the next square". What it learns is the best way to walk, while the way actually walked can be somewhat random, so even without a map it can slowly learn the optimal route.


## Chapter 5: DQN: the maze becomes a photograph

**Stuck.** Show the maze to the robot differently: no more telling it which row and column it is on. Instead, after each step, give it a photograph of the maze.

What happens to the Q table? Each picture takes one row, but there are simply too many pictures. Even if the photo is shrunk to 84×84 and each pixel is only black or white, there are 2 to the 7056th power possible pictures, about 10 to the 2124th[Experiment 3]. The robot cannot possibly see every one of them. Worse, it will almost never see exactly the same picture twice.

So what is needed is not "looking it up" but "generalizing": similar pictures get similar scores. The way to do it is to fit Q with a formula that has knobs. That formula is a neural network, here also called a Q network: it takes in a picture and puts out a score for each action. Working from the structure described in the paper, DQN's network has about 680,000 knobs, standing in for a table with 10 to the 2124th rows[Experiment 3].


### 2013, remembering TD-Gammon from twenty years earlier

DQN was built by Volodymyr Mnih and others at DeepMind. The paper was posted in December 2013, and a stronger version appeared in Nature in 2015[7,8]. We might ask: neural networks had long existed, so why did DQN have to wait until 2013? Its authors faced an awkward situation.

On one side, deep learning had just scored success after success in images and speech. In the introduction they write that past successes of reinforcement learning mostly relied on hand-designed features combined with a linear value function, so the quality of the visual features decided the result. Since deep networks can learn features from raw data on their own, why not let them learn reinforcement learning too[7]?

On the other side was an embarrassing history. TD-Gammon from Chapter 3 was a neural network plus TD, and in the early 1990s it came close to the world's top players. But when others applied the same approach to chess, Go and checkers, the results were far worse. So a view took hold: TD-Gammon was a special case that only worked for backgammon, perhaps because the randomness of the dice made the value function especially smooth[7].

Worse, it had been shown in theory that combining methods like Q-learning with nonlinear function approximation, or with off-policy learning, can make the network diverge (Baird 1995; Tsitsiklis and Van Roy 1997). After that the mainstream retreated to linear functions, which have convergence guarantees[7]. The textbook sums up this danger as the "deadly triad": function approximation, bootstrapping (updating an estimate from an estimate) and off-policy learning. With all three together, instability is possible; with only two, it can be avoided[2]. And DQN was going to use all three.

How did the paper see it? They said TD-Gammon's architecture gave them a starting point: twenty years earlier, this approach could already beat the best human players. With twenty years of hardware progress, plus modern deep networks and scalable reinforcement learning algorithms, might there be a new breakthrough[7]? That "might there be" is where DQN started.


### How they thought about it

They first listed the obstacles clearly: rewards are sparse, noisy and delayed; samples are highly correlated, while deep learning assumes independent samples; and the data distribution shifts as the policy changes, while deep learning assumes a fixed distribution[7].

The answer to the last two is called **experience replay**. Each step's experience (picture, action, score, new picture) is stored in a replay pool that holds many episodes together. During learning, a small batch is drawn at random from the pool for the update, instead of learning only from the step that just happened. The paper lists three benefits. One, each experience can be used many times, which saves data. Two, random drawing breaks up the correlation between consecutive samples, so updates are steadier. Three, in online learning the current parameters determine the next batch of data: if the current best action is to go left, the data is all about going left. The replay pool averages behavior over many past states and smooths out this oscillation[7].

One more sentence connects to the previous chapter: samples from the replay pool were produced by old parameters, so learning must be able to be "off-policy", which is one of the reasons they chose Q-learning[7]. Watkins's idea that "learning and walking can be two different things" paid off here. The network's input is the last 4 grayscale frames stacked together, because one frame is often not enough to judge the situation. The output layer gives one number per action, so a single computation yields the scores of all actions[7].


### The algorithm itself

The whole loop is shown in Figure 6. The formula is still one line: make the network's score Q(s,a) for "this picture, this action" move toward a target:


　　`y = r + γ·max Q(s′,a′)`

This is exactly the update rule of Chapter 4, except that "look up the table and change one cell" has become "turn the knobs so the whole formula gets closer to the target".

![Figure 6. One step of the DQN loop (the target network exists only in the 2015 version)](../images/F6-DQN的流程.png)

In the 2013 version, the target was computed with the same network. The 2015 Nature version added a key part: the **target network**. Every C updates, the current network is copied in full, and for the next C updates the targets are computed with this old copy[8]. Why? The paper's own explanation: an update that raises the score of "this picture, this action" often also raises the scores of "all actions in the next picture". When the target rises along with it, things easily oscillate back and forth or even diverge. Computing the target with old parameters puts a delay between the update and the target, which makes oscillation and divergence much less likely[8]. The paper also switched off the replay pool, the target network and the convolutional network one at a time, and performance dropped clearly each time[8].

The training setup: the same network and parameters for all games; a replay pool holding the last 1 million steps, with 32 drawn each time. The probability of random moves fell from 1 to 0.1 over the first 1 million frames. All rewards were clipped to +1, −1 or 0, so that different games could use the same step size[7].


### Results and what it left behind

Of seven games, DQN beat all previous methods on six and beat a human expert on three. Take Breakout: random play scored 1.2, the best earlier learning method 6, DQN 168 and the human expert 31[7]. By 2015 the set had grown to 49 games, and with the same algorithm, the same network structure and the same parameters, it reached a level comparable to a professional games tester[8]. The paper was also frank: they had no theoretical convergence guarantee; they simply never saw divergence in any experiment[7].

New problems soon appeared. First, the max in Q-learning pushes estimates upward, and later research showed that DQN clearly overestimates in some games[9]. Second, DQN outputs one number per action and then picks the largest among all actions, so there must be a limited number of actions. What if the action is a continuous number like "how many degrees to turn a joint"? Comparing them one by one is impossible. Others later carried DQN's ideas over to continuous actions specifically[10]. That is the next chapter's subject.

**Summary.** There are too many pictures for a Q table, so DQN replaces it with a formula full of knobs, a neural network, that gives similar pictures similar scores. This formula is unstable to learn, so past experiences have to be stored and reviewed in random order, together with a more slowly updated "bullseye" so that the target values do not jitter around.


## Chapter 6: Policy gradients: stop scoring actions and learn how to move

**Stuck.** At the end of the last chapter, DQN gave each action a score and picked the largest. That requires having "individual actions" to pick from. Now swap the robot for a robotic arm, where what has to be decided is "how many degrees to turn the joint": 30°, 30.01°, 30.001°... There are infinitely many actions, and they cannot be scored one by one.

We might ask: if the angle is cut into 360 pieces, isn't that finite? For one joint, yes. With seven joints, each cut into 360 pieces, there are 78 million billion combinations, about 710,000 times the 1.1 trillion of Chapter 1[Experiment 4].

Value methods have two more faults[11]. They tend to look for deterministic behavior, but the best behavior is often random: in rock-paper-scissors, any fixed way of playing will be figured out by the opponent. Also, a slight change in an action's score can swap out the chosen action entirely, and this kind of jump is considered a major obstacle to proving convergence. So the question becomes: **can we stop scoring actions and directly learn "how to move"?** This road is called **policy gradient**: write "how to choose actions" as a probability formula with knobs, and turn each knob in whichever direction raises the total score.


### It is actually older: the 1980s

First, correct an illusion about dates: this road is older than value methods. The textbook's historical notes say that methods related to policy gradients were among the earliest studied in reinforcement learning, were overshadowed by action-value methods in the 1990s, and have only recently regained attention[2]. The starting point was Barto and Sutton around 1981. They combined temporal difference with trial-and-error learning into the Actor-Critic structure: one part takes actions and is called the actor; another scores the actions and is called the critic; the actor improves according to the critic's scores. They used it to learn to balance an inverted pendulum. In that task, there is a failure signal only when the pole falls or the cart runs off the track[2,12].

A few years later, Ronald Williams pushed the question toward neural networks. He was among the authors of the famous 1986 paper on backpropagation (the method for training neural networks)[13,14]. His situation: backpropagation was designed for supervised learning, which has correct answers, while a network in reinforcement learning gets only a single score. The score does not say what each output should have been, so how should the weights be adjusted? His results appeared from 1986 in technical reports and conference papers and were gathered into a full paper in 1992[13].


### How he thought about it

Roughly four steps[13].

**Step one: the network outputs "probabilities", not "actions".** He assumed that exploration comes from randomness in the output. In the maze: on each square the robot does not "choose down" but "draws one with probabilities of 40% down, 30% right and so on", so it naturally tries different routes.

**Step two: the goal is the "expected score", and the method is to follow the gradient.** The gradient is the steepest uphill direction from where you stand on a slope. In the introduction he says that experience with backpropagation shows the gradient to be a powerful and general source of algorithms; the algorithms are often simple and work surprisingly well.

**Step three: without knowing the environment, how do you follow the gradient?** The rule fits in one sentence: if this score is higher than usual, make this choice more likely to happen again; if lower than usual, less likely. He proved that changing things this way time after time moves, **on average**, exactly in the direction in which the expected score rises fastest, with no need to estimate the gradient or to store anything from which it could be computed.

**Step four: give "usual" a name: the baseline.** The theorem says the average direction does not change whatever baseline is chosen. But the conclusion of many simulation experiments was that a self-adjusting baseline can greatly speed up convergence, and sometimes even changes the nature of the result. He gave an example: if every score is positive and there is no baseline, whichever action is chosen gets reinforced, only more or less strongly, so with some probability it gets reinforced all the way onto the worse option.

He thought of continuous actions too: let the network output a mean μ and a standard deviation σ, then draw the action from that bell curve; controlling σ amounts to controlling exploration[13]. The textbook later wrote that he appears to have been the first to show that continuous actions can be handled this way[2].


### The algorithm itself

The rule is one line as a formula:


　　`Δθ = α · (G − b) · ∇ln π(a|s)`

Reading the formula: θ is the knobs of the policy; G is the total score received after this action; b is the baseline, "how much you usually get"; ∇ln π(a|s) is the way of turning that makes this action more likely on this square. Put together: **turn toward making this action more likely by as much as the result beat the usual**; if it was worse than usual, turn the opposite way. This algorithm is called REINFORCE.

Work it by hand once in the maze. At the start, all four knobs are 0, 25% each. The robot draws "down", and the episode walks into the goal after 14 steps with a total of −4.92. That is negative, but the usual level for a random episode is −9.48, so this episode is 4.57 points better than usual. With α = 0.1, the "down" knob gets +0.343 and each of the other three −0.114, and the probabilities become: down 34.5%, the others 21.8% each[Experiment 4]. Had this episode fallen into the pit, with a total of −10, only 0.52 points worse than usual, "down" would have dropped just from 25% to 24.0%[Experiment 4]. The system looks at "better or worse than usual", not at the score itself.

Continuous actions follow the same idea. Top of Figure 7: the target is 30°, turning to 0° loses 1 point and turning to 30° loses 0; start with μ = 0°, σ = 15°. If this draw is 20°, it is 1.14 points better than usual, and the center moves 0.46° toward it. The point is more than one σ from the center, so the bell also widens slightly, to 15.27°; Williams described this behavior[13]. After 10,000 tries, μ reaches 28.8° and σ shrinks to 1.1°; in 100 runs with the same setup, 98 end within 5° of 30°[Experiment 4].

![Figure 7. Two pictures of policy gradients. Top: the policy of one arm joint (a bell curve) slides toward 30° and narrows (one run). Bottom: three ways of learning in the maze; the line is the average of 20 runs, the band the best and worst, and the dot the median number of episodes to reach a score of 1.5](../images/F7-策略梯度.png)


### A baseline alone is not enough

REINFORCE has an old flaw: it waits for an episode to end and then judges every step in it by the episode's total. In an episode of thirty-some steps, which step helped and which dragged things down are all mixed together. Williams himself admitted that even when it succeeds it is usually slow, because it spreads credit or blame evenly over all past moments[13].

This is one of the thorny problems named in Chapter 1: who gets the credit. Chapter 3 showed the remedy: temporal difference, which at every step uses the estimate of the next square to correct the estimate of this one. Plug it in: let a **critic** learn the value V of each square with temporal difference. Each time the actor takes a step, the critic scores it: r + γV(next square) − V(this square), that is, "how much better this step was than expected". The actor adjusts its knobs according to this score[2]. Sutton and others put it bluntly in 2000: learning a value function to reduce variance (so that estimates swing less wildly) seems essential for rapid learning[11].

Try it in the maze. Same maze, same set of 52 knobs (13 squares × 4 directions), three ways of learning. The first is REINFORCE. The second is REINFORCE minus a baseline, with a "usual level" for each square learned from experience. The third is Actor-Critic, with the critic scoring step by step. "Score" means the average total from the start when walking by the current policy: random walking gives −9.48 and the best is 1.81. Each method takes the best of seven step sizes and runs 20 times[Experiment 4]. To reach a score of 1.5, REINFORCE takes a median of 925 episodes, adding a baseline 100 and Actor-Critic 50 (bottom of Figure 7)[Experiment 4]. A note on two easily confused words: something that only uses "the value of each square" for comparison is called a baseline; it is called a critic only if it also uses that value to bootstrap step by step and score on the spot[2].


### What it left behind

Around 2000, this road got its theoretical footing: the effect of a policy change on the total score can be written in an expression that does not need to account for how the state distribution changes, called the policy gradient theorem. Marbach and Tsitsiklis were the first to obtain it, and Sutton and others later obtained it independently[2]. Sutton and others also proved that an actor-critic-style iteration with any differentiable function can converge to a local optimum (climbing to the top of some hill, not necessarily the highest)[11]. Later, DDPG (2015) brought DQN's ideas to continuous actions[10]. A3C (2016) replaced experience replay with multiple parallel actors and brought actor-critic into deep networks[15].

The new problem is hidden in the maze's numbers. All of the above used "the best step size", because without picking the step size, trouble follows. Raise REINFORCE's step size from 0.02 to 0.2 and 11 out of 20 runs end up "locked in" (the score stays below 0); raise it to 1.0 and it is 16[Experiment 4]. Locked in means the policy has been pushed onto a nearly deterministic bad behavior, for example bumping left into the wall at the start again and again with its probability pressed up to 100%, so no other road ever gets tried[Experiment 4]. One bad step does not only drop the score; the data that follows goes bad too. About step size, the textbook writes only that how to set it is "much less clear"[2]. How can each step be neither too small nor too large? That is the next chapter's subject.

**Summary.** When there are too many actions, or they are continuous, each cannot be given a score. Policy gradients have the network output the probabilities of "how to move" directly: if this result is better than usual, make the action more likely to happen again; if worse, the reverse. Add a critic that scores every step and learning becomes faster and steadier. But once a step is too big, it can still go bad all at once.


## Chapter 7: TRPO and PPO: how big a step is safe?

**Stuck.** At the end of the last chapter, raising REINFORCE's step size from 0.02 to 0.2 made 11 out of 20 runs lock in. Small steps learn slowly; with big steps, one bad move not only drops the score, but the next batch of data is collected with that bad policy and goes bad with it. In their GAE paper of the same year, the same group listed this as one of the two great difficulties of policy gradients: the data keeps changing, so it is hard to improve steadily, step by step[16].

Another annoyance: REINFORCE throws each sample away after one use. Data is so expensive; can it be used several more times? These two questions are really one: how far can the new policy be from the old one before the old data stops being trustworthy?


### 2015, University of California, Berkeley

The person who answered was John Schulman. In 2015 he and his colleagues (the GAE paper of that year is signed from UC Berkeley[16]) wrote TRPO[17]. At the time, besides policy iteration and policy gradients, ways to optimize a policy included "derivative-free" methods such as the cross-entropy method: treat performance as a black box, try parameters at random and keep the good ones. Embarrassingly, the black-box methods worked best on quite a few problems, because they were simple. In the introduction they say this is unsatisfying. In theory, gradient methods need fewer samples than derivative-free ones, and gradient optimization had already trained networks with huge numbers of parameters in supervised learning. Bringing that success to reinforcement learning would allow complex and powerful policies to be trained efficiently[17].


### How they thought about it

Roughly three steps[17].

**Step one: first work out how much better the new policy is than the old one.** There is an identity (from a 2002 paper by Kakade and Langford). The new policy's performance equals the old policy's performance plus "the advantage of each step, accumulated along the path of the new policy". **Advantage** is the "how much better than usual" of the last chapter. But this needs the distribution produced by walking with the new policy, which has not walked yet. Using the old policy's distribution instead gives an approximation: for a small step the approximation is reliable, but, they write, it "does not give us any guidance on how big of a step to take".

**Step two: give "how big" a guarantee.** Kakade and Langford had given a lower bound that applies only to a special "mixture policy". TRPO extends it to general stochastic policies, measuring with the "gap" between old and new policies (KL divergence, a measure of how different two probability distributions are). The resulting theorem: as long as each step raises this lower bound, the true performance does not get worse.

**Step three: the theoretical steps are too small, so replace them with a fence.** Following the penalty coefficient the theory recommends gives very small steps. They changed it to a hard constraint: the average gap between old and new policies may not exceed a small number δ. This range near the old policy, where the estimate is still reliable, is called the **trust region**, and within it they push performance up as far as they can. With a few more approximations, networks with tens of thousands of parameters can be trained. Swimming, hopping, walking and playing Atari were all learned, "with little tuning of hyperparameters", with performance mostly rising all the way[17].


### 2017: change only the objective

TRPO is somewhat heavy: each step solves a constrained optimization problem (using numerical methods such as conjugate gradient and line search). In 2017, in the introduction to PPO, Schulman and others at OpenAI wrote that TRPO is relatively complicated. It is also incompatible with noisy architectures (such as dropout) and with architectures where the policy and value share parameters[18]. They wanted TRPO's data efficiency and reliability while using only the most ordinary first-order gradient ascent[18].

The way was to change only the objective. First define the **probability ratio** r: the probability of the new policy choosing this action divided by that of the old policy; at the start r = 1. (This r is not the "reward r" from earlier; the paper writes it this way, and we follow.) TRPO's objective is r × A (A is the advantage). Pushing it up without limit changes the policy too much[18]. PPO's objective is:


　　`L = min( r·A , clip(r, 1−ε, 1+ε)·A )`

Reading the formula: clip squeezes r between 0.8 and 1.2 (ε = 0.2 is the example given in the paper). For a good action (A > 0), once its probability has been raised to 1.2 times the old one, there is no further reward; for a bad action (A < 0), once pushed down to 0.8 times, there is no further reward. Taking the min is deliberate pessimism: credit that is due may be withheld, but every point of penalty that is due is charged[18].

With numbers (Figure 8): A = +2, r = 1.1, the objective is 2.2; r = 1.5 is clipped to 1.2, the objective is 2.4, and pushing higher adds nothing. A = −2, r = 0.5, the objective is −1.6, and pushing lower changes nothing; r = 1.5, the objective is −3.0, the wrong direction, and the penalty is charged in full[Experiment 5].

![Figure 8. PPO's clipped objective (ε = 0.2): how one sample's objective value changes with the probability ratio r. Top: the action is better than usual. Bottom: worse than usual. The hollow circle is the starting point r = 1, and the gray band runs from 0.8 to 1.2](../images/F8-PPO剪切.png)

Pick up the hand calculation from Chapter 6: the probability of "down" at the start rose from 25% to 34.5%, so r = 1.38, already past 1.2. PPO would say "that's enough" at about 30% (r = 1.2)[Experiment 5]. With this "that's enough", the same batch of data can be used for several more rounds: collect a batch with the current policy, do K epochs of minibatch updates on it, then get a new batch. In the paper's continuous control experiments, each batch has 2,048 steps and is used for 10 epochs[18].

We might ask: what happens if you use the data several times without clipping? The paper says doing so has no theoretical justification and in practice often leads to "destructively large policy updates"[18]. It shows in the maze too. Same 52 knobs, 10 episodes per batch, each batch used 10 times, step size 0.02, each setting run 20 times. A final score below 0 counts as locked in, and reaching 1.5 counts as learned[Experiment 5]. Without clipping, 3 runs locked in. With clipping, none did, and the median to learn was 205 episodes, while using each batch only once took 610 (using each batch once with the step size raised to 0.05 also took just 225, so the data savings are not large here). But clipping is no amulet: raise the step size to 0.05 and 13 clipped runs locked in, against 11 unclipped[Experiment 5]. It only stops rewarding moves that go too far; it cannot stop a single step from overshooting.


### Results and what it left behind

The PPO paper compared objectives on 7 simulated robot tasks, running each setting 21 times and normalizing scores so that random = 0 and the best = 1. With neither clipping nor penalty, the average was −0.39, worse than random (one task, HalfCheetah, fell badly). Clipping with ε = 0.2 gave 0.82, the highest of all settings. The various KL penalties were between 0.62 and 0.74[18]. Against other algorithms, PPO did better on almost all continuous control tasks. On Atari its sample efficiency was clearly better than A2C (a version of actor-critic) and comparable to ACER (actor-critic with experience replay), while being much simpler[18]. The paper's conclusion: it has the stability and reliability of trust region methods, and needs only a few lines changed in ordinary policy gradient code[18].

Looking back, though, the maze has been dead all along: the walls do not move, the pit does not dodge, and the rewards are −1, +10 and −10 written by a person. What if an opponent who fights back sits across the table and the position changes with every move? How should one learn then? Could one do without even human game records and learn from zero? That is the next chapter's subject.

**Summary.** When changing a policy, the new one must not stray too far from the old, or the old data stops being reliable. PPO's way: once the preferences of the old and new policies for some action differ by a certain amount, it stops rewarding further drift, so the same batch of data can safely be used a few more times. It only stops rewarding going too far, though; it cannot stop one step from being too big, so the step size still needs care.


## Chapter 8: AlphaGo Zero and AlphaZero: being your own teacher

**Stuck.** At the end of the last chapter, the maze was dead: the walls did not move and the pit did not dodge. Now swap it for a game board with an opponent across the table who fights back, so the position changes with every move. Go has 361 points, each black, white or empty, so counting legal and illegal ones alike there are 3 to the 361st power arrangements, about 10 to the 172nd[Experiment 6]. Worse still, the strongest Go programs of the time had learned from the game records of human experts.


### 2015 to 2017, DeepMind

In October 2015, DeepMind's AlphaGo beat the European champion Fan Hui; in March 2016 it beat Lee Sedol 4 to 1[19]. It worked like this: first, supervised learning trained a policy network to imitate the moves of human experts, then policy gradients (Chapter 6) kept improving it through self-play. A separate value network predicted the winner of a game. The two networks together guided Monte Carlo tree search (MCTS): starting from the current position, it "thinks" a few moves ahead over and over, and moves thought about more often are more worth playing[19].

Yet the authors of AlphaGo Zero wrote their dissatisfaction into the very first paragraph: systems trained on human expert data face data that is often expensive, unreliable or simply unavailable. Even when it is reliable, it may put a ceiling on the system. Reinforcement learning learns from its own experience, can in principle surpass humans and can be used where humans have no experience[19]. Playing against yourself is called **self-play**, and it is an old way of learning games: TD first appeared in a checkers program (Chapter 3), and TD-Gammon was also self-play. But most of these methods needed hand-designed features or an existing program as a sparring partner, and applied to Go they only reached a weak amateur level[19].


### How they thought about it

Roughly three steps[19].

**Step one: give only the rules and start from random moves.** This was the line they set for themselves: no human data and no domain knowledge beyond the rules.

**Step two: having the network simply announce moves is not enough.** Go needs precise and complex "lookahead", that is, reading ahead, so there has to be search.

**Step three, the key one: put search inside the training loop.** They pointed out that the move probabilities given by search are usually much stronger than the network's raw recommendations, so search can be seen as "policy improvement". And the win or loss from playing oneself to the end is a value sample for this stronger policy, which can be seen as "policy evaluation". So make the network move toward the search results and the game outcomes; once it has, the next round of search is stronger. The paper says AlphaGo became its own teacher; the methods section states plainly that the whole algorithm can be understood as approximate policy iteration: first evaluate how good the current way of playing is, then improve it accordingly, taking the two steps in turn. Howard's two steps from Chapter 2, evaluation and improvement, reappeared on the Go board nearly sixty years later.


### The algorithm itself

The network f looks at a position s and reports two things at once: p, the recommended probability of each move; and v, a score estimating how confident the player to move can be of winning (top of Figure 9).

Search works like this: starting from the current position, run many simulations. Each time, walk down the tree, at each step picking the move with the largest "average result Q plus an exploration bonus U". U is proportional to the probability the network recommends, divided by 1 plus the number of times this move has already been visited. So moves that are highly recommended and little tried come first. On reaching a position not seen before, stop, have the network evaluate it once, pass the evaluation all the way back and update the Q values along the path. When the simulations are done, the number of visits to each move is converted into search probabilities π, which can be seen as an improved policy. AlphaGo Zero ran 1,600 simulations per move[19].

Then both sides draw their moves according to π and play a game to the end, where the rules determine the result z. For each position, (s, π, z) is stored and used to train the network:


　　`l = (z − v)² − π·log p`

It means: v moves toward the actual result and p moves toward the search result, each with its own error[19]. The full loss in the paper also has a regularization term against overfitting, omitted here[19].

![Figure 9. One loop of self-play, search and learning (top), and its miniature in tic-tac-toe (bottom): learning from zero, games lost out of 100 against a perfect opponent that never loses; each point is the average of 20 runs](../images/F9-AlphaZero的循环.png)


### Results, and AlphaZero

AlphaGo Zero started from completely random moves and trained for about 3 days, playing 4.9 million games against itself[19]. In 36 hours it passed AlphaGo Lee, which had trained for months. After 72 hours it beat, 100 to 0, the version that had defeated Lee Sedol, using a single machine with 4 TPUs against its opponent's 48. One interesting point: a network trained on human records predicted human moves more accurately, yet the self-taught one was far stronger overall and beat the former within 24 hours. The authors suggest that the strategy it learned differs in nature from the human way of playing[19].

In December 2017, the same people removed the Go-specific parts, extended the method to chess and shogi and called it AlphaZero: draws are allowed, one network is updated continuously, and all three games use the same parameters. It passed Stockfish at chess in 4 hours, Elmo at shogi in under 2 hours and AlphaGo Lee at Go in 8 hours. In 100-game matches, it lost no game to Stockfish and 8 to Elmo[20].


### Shrunk to tic-tac-toe

AlphaGo Zero is too big, so we shrink one: tic-tac-toe, with the same rules, only 5,478 positions, a table in place of the neural network and just 50 simulations per move[Experiment 6]. It starts from a random policy and values of all 0, knowing only the rules. A perfect opponent that never loses (optimal play computed by minimax) serves as the ruler: count how many games out of 100 are lost. We might ask: tic-tac-toe is so simple, what is remarkable about learning it? Right, so we do not look at whether it is learned; we only compare how much difference it makes to put search inside the loop. Results (average of 20 runs, bottom of Figure 9):

- Untrained, with only the rules and 50 simulations, it loses about 50 games;
- After 1,000 self-play games, playing with search it loses 5.8 games, and after 4,000 games, 1.4;
- The same table playing without search: 87 losses at the start, 4.8 after 4,000 games;
- For comparison: training without search, pushing the policy only with the final result, after 4,000 games the network playing alone still loses 64 games[Experiment 6].

The last line is the key: with the same self-play, whether search is inside the loop makes a difference of more than tenfold. This agrees with what the paper says: putting lookahead search inside the training loop makes learning fast and stable[19]. Also, after 4,000 games the table has recorded only about 1,900 positions (out of 5,478). In an unseen position it moves at random, so a robot relying on the table alone still loses 18 games out of 200 on average against a random opponent[Experiment 6]. Go has too many positions to list in a table, so it can only rely on the network to generalize, which was Chapter 5's subject.


### What it left behind

The AlphaGo Zero paper itself states that this approach applies most directly to two-player, zero-sum games with perfect information[19]. What AlphaZero was given is perfect knowledge of the rules: during search, the rules are needed to work out the next position, to tell when the game is over and to score the end[20]. In the real world, nobody hands us such a rulebook.

There is a more basic point too: on the board, winning and losing are iron law, and who won is obvious. But if the task is "write a good answer", who is the judge? That is the next chapter's subject.

**Summary.** AlphaGo Zero first lets the network play at random, then uses search to think through each move more carefully, then has the network learn the moves that search arrived at and who won the game in the end. As the network grows stronger, the next round of search grows stronger with it, round after round, and the whole process needs no human game records, only a rulebook.


## Chapter 9: RLHF and GRPO: when the reward is hard to spell out

**Stuck.** In the last chapter, winning and losing were iron law; the maze's −1 and +10 we also wrote ourselves. But if the task is to have a robot fry an egg, how do you write the reward? In 2017, Christiano and others said at the start of their paper: many tasks have goals that are complex, poorly defined or hard to put into words. A simple reward written off the cuff often gets a machine that only cares about driving that reward up without satisfying what we actually prefer[21]. With language models it is harder still: what counts as a "good answer"?


### 2017: people compare instead of scoring

The authors came from OpenAI and DeepMind[21]. The idea: people cannot state a reward formula, but they can tell which of two performances is better. Having a person serve directly as the reward is too expensive, since reinforcement learning needs hundreds or thousands of hours of experience. So there are two steps: first learn a reward function from human feedback, then optimize it[21].

Each time, a person is shown two short clips of the agent's behavior and asked which they prefer. The reward predictor is trained like this: the probability that the person picks a clip is determined by the difference between the two clips' total predicted rewards, and the larger the difference, the more likely the higher total is picked. The paper compares it to chess ratings: the difference between two players' ratings predicts who wins[21]. The predicted reward is then maximized with the algorithms of Chapters 6 and 7: A2C for Atari and TRPO for robots. Policy gradients were chosen deliberately, because the reward function keeps changing[21]. With feedback on less than 1% of interactions, many tasks were learned; teaching a backflip took about an hour of human time[21].


### 2022 to 2024: moved into language models, then PPO was found too heavy

The training objective of a language model is to predict the next word on a web page, which is not the same as "following the user's instructions helpfully and safely". Ouyang and others at OpenAI continued along the road above and called it RLHF, reinforcement learning from human feedback[22]. Three steps. First, ask labelers to write demonstrations and fine-tune with supervision. Second, have the model write several answers to the same question, have labelers rank them, and use the rankings to train a reward model, that is, a "grader" that has learned to score answers. Third, use PPO to maximize the reward model's score, adding a KL penalty on every word so that it cannot stray too far from the fine-tuned model and exploit loopholes in the reward model[22]. As a result, labelers preferred the 1.3-billion-parameter InstructGPT over the 175-billion-parameter GPT-3[22]. The paper is also frank: what was aligned is only the preferences of a small group of people, not some broader "human values"[22].

But the PPO of step three has to hold four models at once: the policy being trained, the reference model for computing KL, the reward model and a value model[22]. In 2024, the DeepSeek team pointed out in DeepSeekMath that the value model is usually another network of comparable size, a heavy burden on GPU memory and computation. And the reward model often scores only at the last word, so training a value model that is accurate at every word is not easy[23].

Their answer: the baseline need not be learned; the average reward of several answers to the same question can serve[23]. Chapter 6 said the baseline is the "usual level"; answer the same question several times, and the group's average score is the usual level on that question. This is GRPO (Group Relative Policy Optimization)[23].


### The algorithm itself

For each question, sample a group of G answers from the old policy, get rewards r₁ to r_G, then standardize:


　　`A_i = (r_i − group mean) ÷ group standard deviation`

The resulting A_i is called the **group relative advantage**: answer the same question several times, and compare each answer's score against the group's average. Every word in an answer shares this one A_i. The rest follows Chapter 7: probability ratio, clipping and several rounds on the same batch. KL is no longer put into the reward but added directly to the loss as a term[23].

With numbers: 8 answers, 3 right (reward 1) and 5 wrong (reward 0), mean 0.375, standard deviation 0.484; the advantage of a right one is +1.29 and of a wrong one −0.77. If only 1 of 8 is right, its advantage is +2.65. If all are right or all wrong, every advantage is 0 and the group teaches nothing[Experiment 7]. The authors of DAPO raised this as a problem; their fix is to filter out questions where all answers are right or all wrong and resample[24].

![Figure 10. PPO needs four models; GRPO removes the value model, answers the same question several times and compares within the group](../images/F10-PPO与GRPO.png)

A miniature can be tried in the maze too: remove the critic from Chapter 7's PPO and treat each round of 10 episodes as a group. In one group of random walking, 4 episodes reached the goal and 6 fell into the pit; only one was fast, with a total of −6.66, the rest were all below −9.5, and those that fell into the pit were exactly −10. After standardizing, the fast episode's advantage is +2.98 and a pit episode's is −0.39[Experiment 7]. Taking the best step size for each method and running 20 times: the critic version took 205 episodes to reach a score of 1.5; the GRPO miniature took 290, about forty percent slower, but used no critic at all. As for step size, the GRPO miniature never locked in from 0.005 to 0.1, while the critic version began locking in above 0.02[Experiment 7].

We might ask: isn't removing the critic a step backward? In the maze, more or less: the critic is only 13 numbers, very cheap, and GRPO gains nothing. In a language model, though, the critic is another network of the same size. The price is visible too: with one advantage shared by the whole answer, there is no telling which step deserves more credit, and Chapter 1's question of "who gets the credit" is back.


### 2024 to 2025: just hand the reward to a program

In November 2024, the Tülu 3 paper named one practice RLVR, reinforcement learning with verifiable rewards: a reward is given only when the model's answer is verified as correct. It is used for tasks whose answers can be checked, such as math and precise instruction following[25]. In January 2025, DeepSeek-R1 pushed this to the limit: no supervised fine-tuning, just GRPO directly on the base model. There are only two rule-based rewards: whether the final answer is right (math problems check the answer, coding problems run test cases with a compiler) and whether the format is right[26]. R1-Zero's average pass rate on AIME 2024 (the 2024 problems of the American Invitational Mathematics Examination) rose from 15.6% to 77.9% during training; with self-consistency decoding (answering several times and taking the majority), it was 86.7%. Answers grew longer and longer, and the model learned to check itself and to try another approach[26]. Their reason echoes Chapter 8: relying on human-annotated reasoning slows scaling, introduces bias and caps the model at the level of human demonstrations[26].


### What it left behind

Patches followed one after another. The DAPO team experimented with Qwen2.5-32B. At first, plain GRPO scored only 30 on AIME, far below the 47 DeepSeek reached with the same base model. The causes were entropy collapse (outputs becoming more and more alike), reward noise and unstable training. They gave four techniques and reached 50[24]. The Qwen team's GSPO argued that GRPO's word-by-word probability ratios are wrong, that the noise accumulates as answers grow longer and can end in collapse, and computes the ratio over the whole answer instead[27].

The R1 paper itself writes down a more basic limit: pure reinforcement learning depends on a reliable reward signal. Math and code have programs that can judge. For tasks like writing, no reliable reward model can be built; and rewards given by a model get easier to exploit the longer you train, so one can only fall back on human-annotated supervised data and do just a few hundred steps of reinforcement learning[26]. That completes the eight algorithms. Where each stands in AI today is the next chapter's subject.

**Summary.** When the reward cannot be written as a formula, you can ask people to compare which of two answers is better, or let a program judge right and wrong directly. PPO has to hold four models at once, which is too heavy, so GRPO has the same question answered several times and takes the group's average score as the "usual level", with no value model needed.


## Chapter 10: Where the eight algorithms stand in AI today

**Stuck.** Having learned this much, an artificial intelligence student should ask: are these eight algorithms still used today? Which ones stand at the front line, and which have become parts inside others? Instead of ordering by year, read it another way: take Chapter 1's three words, state, action and reward, and fit them onto real systems of today.


### Four settings

| Setting | State | Action | Reward | Algorithm used |
|---|---|---|---|---|
| Language model post-training | The prompt and the words written so far | Writing the next word | Scored by a reward model or judged by a verifier (a program that can tell right from wrong automatically), given only when the answer is finished | PPO, later GRPO[22,23] |
| Quadruped robots | Recent history of joint readings | Target position of each joint (continuous) | Written by people for the task | TRPO (2019), PPO (2021)[28,29] |
| Mathematical proof (AlphaProof) | The proof state in Lean | One proof step | −1 per step used | AlphaZero style: network plus search[30] |
| Language models that search | The reasoning written so far plus retrieved passages | Words written by the model itself, including "go search" | Whether the final answer is right | PPO or GRPO[31] |

Language model post-training was covered in Chapter 9. InstructGPT treats it as a "bandit" with only one step per episode: give a random prompt, write the whole answer, have the reward model score it, and the episode is over[22].

The robot row: in 2019, Hwangbo and others trained a network with TRPO in simulation and deployed it on ANYmal, a quadruped robot the size of a medium dog. 9 days in simulation took only 4 hours of real computation, and a personal computer with one GPU was enough; the gap between simulation and the real machine was filled by an "actuator network" trained with supervised learning[28]. In 2021, Rudin and others simulated thousands of robots at once on a single GPU, switched to PPO and cut training to walk on flat ground to under 4 minutes, and on rough terrain to 20 minutes[29]. Games use the same kit. In April 2019, OpenAI Five beat the Dota 2 world champions 2 to 0. It was trained with PPO, with advantages estimated by GAE (using temporal difference errors to estimate advantage), on data from self-play, for 10 months[32].

The mathematical proof row is the most interesting. Chapter 8 said AlphaZero needs a perfect set of rules; Chapter 9 said verifiable rewards need a program that can judge right and wrong automatically. Lean (a piece of mathematical proof software) provides both: it defines which proof steps are legal and can also judge whether the whole proof is correct. So AlphaZero walked off the game board. AlphaProof solved 3 of the 5 non-geometry problems of the 2024 International Mathematical Olympiad and, combined with another system, reached a silver-medal score, at the price of days of computation[30]. Its reward is just like our maze's: 1 point off for each proof step, which encourages short proofs[30].

In the last row, Search-R1, the retrieved passages are the environment's reply, not the model's own actions, so during training these words have to be masked out of the loss, and only the words the model wrote itself are trained[31]. Telling state apart from action is here a very real engineering detail.


### A comparison table

| Algorithm | Where it stands today |
|---|---|
| Dynamic programming | Foundation: the targets of all later value methods come from "one-step reward plus the value of the next square"; it needs a complete map and is used directly only on small problems where the map is known |
| Temporal difference | A part: its error is used to estimate advantage (GAE); it is inside OpenAI Five, Rudin's robots and InstructGPT[22,29,32] |
| Q-learning | The old method for discrete actions, and the core of DQN |
| DQN | Tasks with image input and limited actions; the PPO paper notes it has not been shown to work well on continuous control benchmarks[18] |
| Policy gradient, Actor-Critic | All the later workhorses come from this branch: PPO is actor-critic, and GRPO is a variant of PPO[23] |
| TRPO → PPO | Used in all three of robots, games and language models[22,28,29,32] |
| AlphaGo Zero → AlphaZero | Domains with clear rules that can be simulated: board games, and then mathematical proof[30] |
| RLHF → GRPO / RLVR | Post-training of language models: InstructGPT, DeepSeekMath, Tülu 3, DeepSeek-R1[22,23,25,26] |


### The maze contest

We might ask: have all the old algorithms been retired? Back to the maze, to compare once more with the same ruler: how many episodes does it take for the score of "just following it" (picking only the largest direction on each square) to reach 1.5, where the best is 1.81. Each algorithm takes its own best step size from the earlier chapters, runs 20 times and reports the median[Experiment 8]. Dynamic programming needs no episodes, but it needs a complete map and converges after 6 sweeps. Q-learning, 20 episodes; REINFORCE, 105 episodes, or 20 with a baseline; Actor-Critic, 20 episodes; PPO with clipping, 60 episodes; the GRPO miniature, 65 episodes.

The result is a little surprising: in this small maze, the Q-learning of 1989 is no slower than the PPO of 2017. The later algorithms did not come to be faster here. They came for conditions this maze does not have: pictures (Chapter 5), continuous actions (Chapter 6), an opponent who fights back (Chapter 8) and a reward that is hard to spell out (Chapter 9). When choosing an algorithm, look first at which condition your problem lacks.

**Summary.** Each of the eight algorithms deals with one kind of condition, and today's systems often combine several. PPO, for example, uses temporal difference, and AlphaProof is AlphaZero plus the rules of mathematical proof.


## Chapter 11: Looking back: stuck eight times, three thorny problems

**Stuck eight times.** In the same maze, changing only one condition each time, the previous chapter's method fails and the next algorithm takes the stage. Figure 11 lines up the eight sticking points: each row is a chapter, showing what changed in the maze, where it got stuck and who entered.

![Figure 11. The chain of problems: each row is one case of "the maze changed and the old method failed"; the three columns on the right are the three thorny problems named in Chapter 1, filled in only where the text mentions them](../images/F11-问题链总图.png)

**Three thorny problems.** The three columns on the right are the three questions named back in Chapter 1. No algorithm solved them once and for all; each time they reappear in another form.

- **Who gets the credit.** In Chapter 3, temporal difference uses the estimate of the next step to pass credit backward; in Chapter 6, a critic scores step by step; in Chapter 8, AlphaGo Zero records the whole game's result against every position in that game[19]; in Chapter 9, GRPO has every word in an answer share one advantage, and DeepSeekMath even tried "process supervision", scoring by step, for this[23].
- **Try a new road or keep to the old one.** The ε-greedy of Chapter 4; in Chapter 5, the probability of random moves falls slowly from 1 to 0.1; in Chapter 6, Williams uses the standard deviation σ to control how far to explore; in Chapter 8, AlphaGo Zero samples by search probability for the first 30 moves and adds noise at the root node, so that every move has a chance of being tried[19]; in Chapter 9, DAPO treats "entropy collapse" as a flaw to fix: the policy becomes more and more uniform and stops exploring[24].
- **Not knowing the map.** Chapter 2 needs a complete map; Chapters 3 and 4 do not; by Chapter 8, AlphaZero again needs a perfect set of rules; in Chapter 10, Lean brings the rules into mathematical proof.

**What is still unsolved.** Three things, each of which someone has put in writing:

- **Where rewards come from.** The DeepSeek-R1 paper itself writes that math and code have programs that can judge; for tasks like writing, no reliable reward model can be built, and rewards given by a model get easier to exploit the longer you train[26]. The InstructGPT paper also admits that what it aligned to is only the preferences of a small group of people[22].
- **Where rules come from.** The AlphaGo Zero paper states that the approach applies most directly to two-player, zero-sum games with perfect information[19].
- **Whether training is stable.** The authors of GSPO say that GRPO, when training large models, can suffer catastrophic, irreversible collapse[27]. Our maze is the same: with big steps, some runs lock in; clipping is no amulet either (Chapter 7).

Looking back, the eight algorithms are really one story. Again and again the robot meets new trouble in the maze, and it forces out a new method: with no map came temporal difference; with directions to choose came Q-learning; with too many pictures came DQN; with continuous actions came policy gradients; with one bad step came PPO; with an opponent fighting back came AlphaZero; with a reward hard to spell out came RLHF and GRPO. The methods keep changing, but the thorny problems are always there: who gets the credit, a new road or the old one, and not knowing the map. Most of today's systems combine these methods, and the difficulties they meet are stated clearly in the papers: where rewards come from, where rules in the real world come from, and how to keep training from collapsing. None of these three has been settled yet.


## References

[1] ACM. ACM A.M. Turing Award honors two researchers who led the development of cornerstone AI technology[EB/OL]. 2025-03-05. https://awards.acm.org/about/2024-turing

[2] Sutton R S, Barto A G. Reinforcement learning: an introduction[M]. 2nd ed. draft (Nov 2017). Places cited in this article: §1.7, §4.7, Example 6.2, Example 6.6 and the notes at the end of §6.5, §11.3, Example 3.5, Chapter 13 (including the historical notes at its end).

[3] Bellman R. Eye of the hurricane: an autobiography[M]. Singapore: World Scientific, 1984: 159. (Quoted from the "History of the name" section of Wikipedia's "Dynamic programming" entry; the original book was not consulted. The doubt about the timeline comes from Russell & Norvig as cited in that entry.)

[4] Sutton R S. Learning to predict by the methods of temporal differences[J]. Machine Learning, 1988, 3(1): 9-44.

[5] Tesauro G. Temporal difference learning and TD-Gammon[J]. Communications of the ACM, 1995, 38(3): 58-68.

[6] Watkins C J C H. Learning from delayed rewards[D]. Cambridge: University of Cambridge, King's College, 1989.

[7] Mnih V, Kavukcuoglu K, Silver D, et al. Playing Atari with deep reinforcement learning[EB/OL]. arXiv:1312.5602, 2013.

[8] Mnih V, Kavukcuoglu K, Silver D, et al. Human-level control through deep reinforcement learning[J]. Nature, 2015, 518(7540): 529-533.

[9] van Hasselt H, Guez A, Silver D. Deep reinforcement learning with double Q-learning[EB/OL]. arXiv:1509.06461, 2015.

[10] Lillicrap T P, Hunt J J, Pritzel A, et al. Continuous control with deep reinforcement learning[EB/OL]. arXiv:1509.02971, 2015.

[11] Sutton R S, McAllester D, Singh S, et al. Policy gradient methods for reinforcement learning with function approximation[C]// Advances in Neural Information Processing Systems 12. Cambridge, MA: MIT Press, 2000: 1057-1063.

[12] Barto A G, Sutton R S, Anderson C W. Neuronlike adaptive elements that can solve difficult learning control problems[J]. IEEE Transactions on Systems, Man, and Cybernetics, 1983, SMC-13(5): 834-846.

[13] Williams R J. Simple statistical gradient-following algorithms for connectionist reinforcement learning[J]. Machine Learning, 1992, 8(3-4): 229-256.

[14] Rumelhart D E, Hinton G E, Williams R J. Learning representations by back-propagating errors[J]. Nature, 1986, 323(6088): 533-536.

[15] Mnih V, Badia A P, Mirza M, et al. Asynchronous methods for deep reinforcement learning[EB/OL]. arXiv:1602.01783, 2016.

[16] Schulman J, Moritz P, Levine S, et al. High-dimensional continuous control using generalized advantage estimation[EB/OL]. arXiv:1506.02438, 2015.

[17] Schulman J, Levine S, Moritz P, et al. Trust region policy optimization[C]// Proceedings of the 32nd International Conference on Machine Learning. 2015. arXiv:1502.05477.

[18] Schulman J, Wolski F, Dhariwal P, et al. Proximal policy optimization algorithms[EB/OL]. arXiv:1707.06347, 2017.

[19] Silver D, Schrittwieser J, Simonyan K, et al. Mastering the game of Go without human knowledge[J]. Nature, 2017, 550(7676): 354-359.

[20] Silver D, Hubert T, Schrittwieser J, et al. Mastering chess and shogi by self-play with a general reinforcement learning algorithm[EB/OL]. arXiv:1712.01815, 2017.

[21] Christiano P F, Leike J, Brown T B, et al. Deep reinforcement learning from human preferences[EB/OL]. arXiv:1706.03741, 2017.

[22] Ouyang L, Wu J, Jiang X, et al. Training language models to follow instructions with human feedback[EB/OL]. arXiv:2203.02155, 2022.

[23] Shao Z, Wang P, Zhu Q, et al. DeepSeekMath: pushing the limits of mathematical reasoning in open language models[EB/OL]. arXiv:2402.03300, 2024.

[24] Yu Q, Zhang Z, Zhu R, et al. DAPO: an open-source LLM reinforcement learning system at scale[EB/OL]. arXiv:2503.14476, 2025.

[25] Lambert N, Morrison J, Pyatkin V, et al. Tülu 3: pushing frontiers in open language model post-training[EB/OL]. arXiv:2411.15124, 2024.

[26] DeepSeek-AI. DeepSeek-R1 incentivizes reasoning in LLMs through reinforcement learning[J]. Nature, 2025, 645: 633-638.

[27] Zheng C, Liu S, Li M, et al. Group sequence policy optimization[EB/OL]. arXiv:2507.18071, 2025.

[28] Hwangbo J, Lee J, Dosovitskiy A, et al. Learning agile and dynamic motor skills for legged robots[J]. Science Robotics, 2019, 4(26): eaau5872. arXiv:1901.08652.

[29] Rudin N, Hoeller D, Reist P, et al. Learning to walk in minutes using massively parallel deep reinforcement learning[C]// Conference on Robot Learning (CoRL), 2021. arXiv:2109.11978.

[30] Hubert T, Mehta R, Sartran L, et al. Olympiad-level formal mathematical reasoning with reinforcement learning[J]. Nature, 2025, 651: 607-613.

[31] Jin B, Zeng H, Yue Z, et al. Search-R1: training LLMs to reason and leverage search engines with reinforcement learning[EB/OL]. arXiv:2503.09516, 2025.

[32] OpenAI, Berner C, Brockman G, et al. Dota 2 with large scale deep reinforcement learning[EB/OL]. arXiv:1912.06680, 2019.


## Appendix A: The maze and the symbols


### A.1 The maze used throughout

```
S . . .
. # . .
. . . X
. . . G
```

Size 4×4, coordinates written as (row, column), with (0,0) at the top left. S is the start (0,0); G is the goal (3,3); X is the pit (2,3), directly above the goal; # is the wall (1,1).

Actions: up, down, left, right, with certain outcomes. Hitting the wall or the border leaves you in place and still costs 1 point.

Rewards: −1 per step; +10 for walking into the goal; −10 for falling into the pit; reaching the goal or the pit ends the episode. Discount γ = 0.9.

Optimal values (checked with assert in the scripts): 10 at 1 step from the goal, 8 at 2 steps, 6.2 at 3, 4.58 at 4, 3.122 at 5 and 1.8098 at the start (6 steps). The goal can only be entered from (3,2), because (2,3) is the pit.


### A.2 Table of symbols

| Symbol | Meaning |
|---|---|
| s | State: where the robot is standing now |
| a | Action: what it does on this step |
| r | Reward: points received for this step (in Chapter 7, r is the probability ratio, as the PPO paper writes it; that chapter says so) |
| π | Policy: how actions are chosen in each state (in Chapter 8, π is the improved policy obtained by search) |
| V, Q | State value, action value: how many points can be collected in total from here on |
| γ | Discount: the later a score arrives the less it is worth; 0.9 throughout |
| α | Step size (also learning rate): how much to change each time |
| ε | Exploration probability (ε-greedy in Chapter 4); in Chapter 7, ε is the clipping width, 0.2 |
| θ | Parameters of the policy or network, called "knobs" in the text |
| G, b, A | Return (total score of an episode), baseline ("usual level"), advantage (how much better than usual); in Chapter 9, G is the number of answers in a group |
| μ, σ | Center and width of the bell curve (Chapter 6, continuous actions) |


## Appendix B: List of experiment scripts

The worked numbers in the text are all computed by the scripts below, which pin the numbers down with assert: if a number does not match, the script raises an error. To run: uv run --with numpy python3 script_name (the plotting scripts also need matplotlib). The scripts are in the project's "实验" (experiments) folder, and the figure-drawing scripts are in the "图" (figures) folder.

| No. | Script | What it does |
|---|---|---|
| Experiment 1 | maze_demo.py | Value iteration, temporal difference and Q-learning on the 4×4 maze; the examples of Chapters 1 to 4 are all checked here (shared parts are in maze_core.py). |
| Experiment 2 | cliff_walking.py | Cliff walking: Q-learning versus Sarsa, averaged over 100 runs, step size α = 0.5. |
| Experiment 3 | ch5_numbers.py | The two numbers of Chapter 5: the number of pictures (2 to the 7056th) and the number of network parameters worked out from the paper's structure. |
| Experiment 4 | ch6_policy_gradient.py | REINFORCE, with baseline, and Actor-Critic; the best of 7 step sizes for each, 20 independent runs of 3,000 episodes each, with scores computed exactly from the current policy (in the script, each step is also multiplied by γ to the power t, as in the textbook); plus a small experiment with a Gaussian policy for continuous actions. |
| Experiment 5 | ch7_ppo_clip.py | PPO's clipped objective and reusing the same batch for several rounds; each setting has 20 independent runs of 3,000 episodes. |
| Experiment 6 | ch8_alphazero_lite.py | The tic-tac-toe miniature: a table in place of the network, 50 simulations per move, 20 independent runs; the "perfect opponent" is computed by minimax. |
| Experiment 7 | ch9_grpo_lite.py | The GRPO miniature: the critic removed, 10 episodes per round as a group, standardized within the group; setup as in Chapter 7. |
| Experiment 8 | ch10_arena.py | The maze contest: each algorithm takes its own best step size, 20 independent runs each, counting the episodes until the score of "just following it" reaches 1.5. |
