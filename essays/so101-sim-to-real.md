---
title: Does Heuristic Learning survive Sim-to-Real?
subtitle: On a cheap robot arm, for tight tabletop tasks, yes. The code that passed in simulation did not survive the real arm unchanged. The loop that kept rewriting it did.
summary: An agent writes the code, simulation tests it, a real arm runs it. What carried over, and what did not.
date: 2026-12-29
lang: en
---
# Does Heuristic Learning survive Sim-to-Real?

Since December 23 I have been letting Claude Opus 5.6 write the Python programs that move a small, cheap robot arm: test them in MuJoCo, run them on the real arm, read what failed, rewrite.

Jiayi Weng has a name for this, Heuristic Learning ([Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/), May 2026): the policy is code, and a coding agent improves it from feedback by editing it, not by gradient descent. The control examples in his follow-up, [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/), run in simulators.

A real arm adds joints that stick, a camera that disagrees with the arm, and parts that move when touched. So does the idea survive the trip?

<figure><video controls playsinline preload="metadata" poster="../images/so101-sim-to-real/demo.jpg" src="../images/so101-sim-to-real/demo.mp4" style="display:block;width:100%;max-width:405px;margin:0 auto;border-radius:6px"></video><figcaption>Demo video (2 min 17 s): moving a bar between slots, stacking rings, and standing fallen parts back up. Speed-ups are labelled on screen. The counter in the ring segment runs over the 31 complete rounds out of 36.</figcaption></figure>

## What I tried it on

An SO-101 with cheap servos and no force sensors, its base just resting on the table. One camera looks down from above, one sits on the wrist. Nothing is fixed down, neither the slot box nor the peg.

There is no RL training, and no neural net drives the arm. The only learned part is a 34 KB linear classifier that looks at a fixed patch of the wrist camera image and says whether the flat ring in the hand is level or tipped; if it is tipped, the arm levels it on the table first. The rest is about 11,000 lines of Python (644 KB), so not that tiny. The long unattended runs cost no tokens. A few earlier single runs had Gemini Robotics-ER choose the next step from a photo; it never produced motion.

| Task | Clearance per side | Result on the real arm |
| --- | --- | --- |
| Move a thin bar between two slots | 1 mm | 30 of 30 unattended round trips |
| Stack two rings on a loose peg | 0.5 mm | 31 of 36 unattended rounds |

After calibration the arm still lands a few millimetres off, and the clearances are a millimetre or less. Most of the work lives in that gap.

## What the simulator left out

### Joints stick

In an early touch calibration, two probes stopped more than 1 cm above the table: the program read a lagging joint as contact. Later, lifting the bar, the arm shook the whole way up, because shoulder and elbow friction were nearly three times my estimate.

The old pick and place had passed more than a hundred runs in simulation. With the measured friction and stiffness added, plus a few millimetres of placement error, it succeeded at the first try in only 28 of 40 random layouts.

### The base tips

A ring caught on top of the peg while the arm kept pushing down. The joint readings said the hand had dropped 24 mm. Measured from video, it had dropped 8. The base had lifted at the front, and nothing in the readings said so.

In simulation the base was bolted down, so more than a hundred test layouts never showed it. Once the base could tip, the same motion seated only 76 of 100 rings at the first try. A gentler motion that lets gravity finish the job seated 97.

### The camera and the arm disagree

Parts seen by the camera sat about 3 mm from where the hand thought they were. Only after many rounds did a second error show: left to right, the two differed in scale by about 1.6%, around 4 mm with parts on opposite sides. The arm now measures both by placing a ring at nine spots, in about three minutes.

### A stiff elbow

The real elbow needs about twice its sliding friction to start, then jumps. With that and other real-world spreads in the simulator, the insertion I had run on the arm succeeded in only 23 of 49 trials. The rewrite keeps the elbow still near the box.

### Things nobody drew

Glare on the mat made part of a white ring disappear. The wrist camera bumped into the arm's own base while standing up a toppled stack; turning the wrist 180 degrees fixed it.

## Tight fits without a force sensor

- **Don't aim, scoop.** Holding the ring straight above the peg worked 8 times in 40 in simulation. Tilting it 38 degrees and dragging its low edge into the peg catches errors of a few millimetres.
- **Back off when stuck.** Lifting 4 mm lets a bent peg straighten: first-try successes for the flat ring went from 30 of 56 to 55 in simulation.
- **Use the loose box.** The arm pushes the bar until the slot walls press on it, then works out from the joint readings where the box ended up, at most 0.8 mm off in simulation.
- **Feel by closing the fingers.** Closing on empty air above the part means it is seated; catching it means it leans.
- **Compare the arm with itself.** Note the effort of lowering through free air, and stop when it rises well above that.
- **Never assume a motion finished.** In simulation a half-finished scoop once looked like success because the height matched. Every segment is now checked.

## Doing it again and again

One success can be luck, so the arm stacked the rings, took them off, laid them out and started over. Of 36 rounds on December 26, 31 were complete, including 21 in a row, with nobody touching the table. The night after next it ran 29 more while the code was still changing; the last version got 11 of 12.

The five failures of the first set were ordinary: a bad packet on the serial line, a ring standing on its edge like a coin, a peg dragged over, a drag that pressed into the mat, a ring let go too early. Each became a fix in code. The arm also learned to clean up: it lays a fallen part along its own reach, tips it past its balance point and lets gravity stand it up, and lifts a toppled stack in one piece.

## What I make of it

For these tasks, the idea survives, under three conditions.

**Record everything.** When the base moves, the joint readings give a wrong number without any error. The cameras catch it.

**Make the simulator as bad as the arm.** Until then its success rate means little.

**Let the program check and recover.** Never failing is very hard. Noticing and tidying up is achievable.

What carries over from simulation to the real arm is not the code, but the loop that keeps rewriting it.

## What this does not show

- One arm and a few tasks, with parts I measured myself. A new task needs new perception and motion code.
- No comparison with a learned policy.
- The counts are small: 30 round trips and 36 rounds.
- The figures marked as simulation are not success rates on the real arm.

Still, big networks may not be the only route to tight-clearance manipulation.

## Build logs

The day-by-day details are in Projects on this blog:

- [[so101-cube-plate|Pick and place: a cube onto a plate]]
- [[so101-slot-swap|Align and insert: the bar between slots]]
- [[so101-ring-stack|Thread and set upright: the rings]]

## References and credits

- Weng, J. (2026). [Learning Beyond Gradients](https://trinkle23897.github.io/learning-beyond-gradients/).
- Weng, J. (2026). [Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/).
- The arm model in simulation is from [TheRobotStudio's SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) and Ekumen (Apache-2.0); the simulator is MuJoCo.
