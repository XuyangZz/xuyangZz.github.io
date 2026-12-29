---
title: Does Heuristic Learning survive Sim-to-Real?
date: 2026-12-29
lang: en
---
# Does Heuristic Learning survive Sim-to-Real?

On a cheap robot arm, for tight tabletop tasks, it did. The code that passed in simulation did not survive contact with the real arm unchanged. What carried over was the loop: test, run, read the failure, rewrite the code.

<figure><video controls playsinline preload="metadata" poster="../images/so101-sim-to-real/demo.jpg" src="../images/so101-sim-to-real/demo.mp4" style="display:block;width:100%;max-width:405px;margin:0 auto;border-radius:6px"></video><figcaption>Demo video (2 min 17 s): moving a bar between slots, stacking rings, and standing fallen parts back up. Speed-ups are labelled on screen. The counter in the ring segment runs over the 31 complete rounds out of 36.</figcaption></figure>

## The question

In *Beating Neural Nets with Code*, Jiayi Weng describes Heuristic Learning: the policy is code, and a coding agent improves it from feedback by editing it, not by gradient descent. The control examples in that post run in simulators.

A real arm adds joints that stick, a camera that disagrees with the arm, and parts that move when touched. I had been working on the same hunch, independently, since December 23. I had Claude Opus 5.6 write Python motion programs for a low-cost arm, test them in MuJoCo, run them on the real arm, and fix what failed.

## Setup

- **Arm:** an SO-101 with cheap servos and no force sensors. Its base only rests on the table.
- **Cameras:** one overhead, one on the wrist.
- **Parts:** nothing is fixed down, neither the slot box nor the peg.
- **Code:** about 11k lines of Python (644 KB), so not that tiny.
- **Learning:** no RL training, and no neural net drives the arm. The only learned part is a 34 KB linear classifier. The 34 KB linear classifier runs only on the real arm. From a fixed patch of the wrist camera image, it decides whether the held flat ring is level or tipped up on the right or left. If tipped, the arm levels it on the table before placing it on the peg.
- **Run time:** the long unattended runs cost no tokens. A few earlier single runs used Gemini Robotics-ER to choose the next step from a photo. It never produced motion.

## Results on real hardware

| Task | Clearance per side | Result |
| --- | --- | --- |
| Move a thin bar between two slots | 1 mm | 30/30 unattended round trips |
| Stack two rings on a loose peg | 0.5 mm | 31 of 36 unattended rounds |

The arm also stands fallen rings and the peg back up by itself.

After calibration the arm still lands a few millimetres off. The clearances are a millimetre or less. Most of the work lives in that gap.

## What the simulator left out

### Joints stick

In an early touch calibration, two probes stopped more than 1 cm above the table. The program read a lagging joint as contact. Later, lifting the bar, the arm shook the whole way up: shoulder and elbow friction were nearly three times my estimate.

The old pick and place had passed over a hundred runs in simulation. With the measured friction and stiffness added, plus a few millimetres of placement error, it succeeded on the first try in only 28 of 40 random layouts.

### The base tips

A ring caught on top of the peg while the arm kept pushing down. The joint readings said the hand had dropped 24 mm. Measured from video, it had dropped 8 mm. The base had lifted at the front.

In simulation the base was bolted down, so more than a hundred test layouts never showed this. Once it could tip, the same motion seated only 76 of 100 rings on the first try. A gentler motion that lets gravity finish the job seated 97.

### The camera and the arm disagree

Parts seen by the camera sat about 3 mm off from where the hand thought they were. Only after many rounds did a second error show: left to right, the two differed in scale by about 1.6%, around 4 mm when parts sat on opposite sides. The arm now measures both itself by placing a ring at nine spots, in about three minutes.

### A stiff elbow

The real elbow needs about twice its sliding friction to start, then jumps. With that and other real-world spreads in the simulator, the insertion version I had run on the arm succeeded in only 23 of 49 trials. The rewrite keeps the elbow still near the box.

### Things nobody drew

Glare on the mat made part of a white ring disappear. The wrist camera bumped into the arm's own base while standing up a toppled stack. Turning the wrist 180 degrees fixed it.

## Tight fits without a force sensor

- **Don't aim, scoop.** Holding the ring straight above the peg worked 8 times in 40 in simulation. Tilting it 38 degrees and dragging its low edge into the peg catches errors of a few millimetres.
- **Back off when stuck.** Lifting 4 mm lets a bent peg straighten. In simulation, first-try successes for the flat ring went from 30 of 56 to 55 of 56.
- **Use the loose box.** The arm pushes the bar until the slot walls press on it, then works out where the box ended up from joint readings. In simulation the estimate was off by at most 0.8 mm.
- **Feel by closing the fingers.** If they close on empty air above the part, it is seated. If they catch it, it is leaning.
- **Compare the arm with itself.** It records the effort of lowering in free air, then stops when the effort rises well above that.
- **Never assume a motion finished.** In simulation, a half-finished scoop once looked like success because the height matched. Each segment is now checked.

## Doing it again and again

One success can be luck, so the arm stacked the rings, took them off, placed them and started over. Of 36 rounds on December 26, 31 were complete, including 21 in a row, with nobody touching the table. A fixed program made the decisions.

The five failures were ordinary: a bad packet on the serial line, a ring standing on its edge like a coin, a peg dragged over, a drag that pressed into the mat, and a ring let go too early. Each became a fix in code.

The arm also learned to clean up. It lays a fallen part along its own reach, tips it past its balance point and lets gravity stand it up. A toppled stack it lifts in one piece.

## So does it survive?

For these tasks, yes, under three conditions.

1. **Record everything.** Joint readings alone give a wrong number without any error when the base moves. Two cameras catch it.
2. **Make the simulator as bad as the arm.** Until then its success rate means little.
3. **Let the program check and recover.** Never failing is very hard. Noticing and tidying up is more achievable.

## What this does not show

- One arm and a few tasks, with parts I measured. A new task needs new perception and motion code.
- No comparison with a learned policy.
- The counts are small: 30 round trips and 36 rounds.
- Simulation figures above are labelled as such and are not real-arm success rates.

Still, big networks may not be the only route to tight-clearance manipulation.

## Build logs

The day-by-day details are under Projects on this blog:

- [[so101-cube-plate|Pick and place: a cube onto a plate]]
- [[so101-slot-swap|Align and insert: the bar between slots]] (written before the 30-round run)
- [[so101-ring-stack|Thread and set upright: the rings]]
