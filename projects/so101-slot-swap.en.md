---
title: Hands for Gemini (2): Align and Insert — a Bar into the Next Slot
subtitle: A white bar, 8 mm thick, has to move from one 10 mm slot to the one beside it. On its first try the real arm shook and froze in mid-air. Less than four days later it did the round trip 30 times on its own.
summary: Moving a white bar to the next slot, with 1 mm of play on each side and a box that is not fixed.
date: 2026-12-25
---
# Hands for Gemini (2): Align and Insert — a Bar into the Next Slot

The second task sounds small. A white box has two slots side by side, and a white bar stands in the left one. The arm has to pull it out and put it into the right one.

The trouble is that nothing cooperates. The bar is as white as the box. It is 8 mm thick in a 10 mm slot, which leaves 1 mm on each side, while the calibrated arm still lands 2 to 4 mm off. And the box is light and not fixed, so it slides as soon as a finger touches it.

![The real parts: the box with two slots and the white bar. The post and rings below belong to the next task](../images/so101-slot-swap/parts-photo.jpg)

The roles are the same as in [[so101-cube-plate|the first task]]. Claude (Anthropic's AI) writes the code, runs the simulations and reads the data. I measure things, place the box and give the go-ahead before every power-up. There are no demonstrations and no trained model. On the real arm a local program decides and moves; Gemini has so far only looked at photos of this task offline.

Having a large model write programs that control a robot is not new ([Code as Policies](https://arxiv.org/abs/2209.07753)). What I wanted to see is how far such programs get with a small arm, a desk and almost nothing held in place.

## What it can do

<ul class="timeline">
<li><time>Dec 24, 12:01</time><span>First run on the real arm. It shakes while holding the bar, then stops in mid-air.</span></li>
<li><time>Dec 24, 18:49</time><span>First complete swap. The bar goes in at the first try.</span></li>
<li><time>Dec 26</time><span>The simulated elbow turns out to be far smoother than the real one. The insertion gets redone.</span></li>
<li><time>Dec 28, 00:52</time><span>Thirty rounds in a row, with nobody watching. All done by 01:29.</span></li>
</ul>

From settling on a plan to the first complete swap took 25 hours. That last line means 30 round trips, or 60 swaps, every one completed, at about 48 seconds a round trip.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/rounds30.jpg" src="../images/so101-slot-swap/rounds30.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Thirty rounds in a row on the real arm: overhead camera, 30x speed. The few times the bar is set down on the desk, the arm has found it crooked and is gripping it again.</figcaption></figure>

The small things in between say more than the number. At the start the box stood in a bad spot, so the arm used the bar, still in its slot, as a handle and dragged the box to where it could work. Four times the bar did not go all the way in; it noticed each time and fixed it. In the last few minutes the wrist camera dropped off, and it carried on with the overhead one.

### The box runs away, so push it

The first idea was to rock the bar inside its slot: once it has touched both walls, the slot is in the middle. That only works if the box stays put. Double-sided tape would have done it, but we left the box loose. That was the point, and the box also had to be moved around to try new places.

With the box loose, the trick fails. Push the bar against a wall and the box simply goes along, and the arm feels nothing. In 28 random layouts in simulation it never succeeded.

So we turned the sliding to our advantage. Hold the bar and push it one way, further than the play, and a slot wall has to end up against it. Push once along the slot and once across, and the slot's position is settled without feeling any force. Where the box went can be computed from the joint readings: it stays still while the bar does not touch a wall, and follows once it does.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/loose.jpg" src="../images/so101-slot-swap/loose.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, same layout; the yellow frame marks where the box started. The old method waits for a wall to stop it while the box turns along. The new one pushes the box and then computes where it ended up.</figcaption></figure>

The same 28 layouts all succeeded. On the real arm, the position computed from the joint log was within 2 mm of what the photo showed.

### You can't see the bar, so look for the shadow

Seen from above, the white bar and the white box are one patch of white. The plan was to stick a bit of blue tape on the bar. We tried without it first, and that turned out to work.

The bar cannot be seen, but the empty slot can: there is a shadow at the bottom of it. Whichever slot is darker is the empty one.

![Close-up of a real photo. The empty slot is grey; beside the bar there is only a thin shadow](../images/so101-slot-swap/white.jpg)

Gemini tripped here once. Looking at the raw photos, it took the grey floor of the empty slot for the bar in 1 of 6 tries. Given a close-up with the contrast raised, it was right both times, including on the photo it had got wrong.

### A last pinch with the fingers

There is only 1 mm of play. If the aim is off, one end of the bar lands on the rim of the slot, the hand keeps pushing down, and the bar tilts between the fingers. The hand reaches its height, so the program thinks the bar is in.

Photos don't help. In simulation we put the bar 2 to 3 mm off on purpose, 12 times. It leaned every time, and the program, looking at the photo, called 7 of them seated.

The fix is crude. After letting go, the hand rises to just above the bar and closes its fingers. If the bar is all the way in, they close on nothing; a leaning bar sticks up higher and gets caught. All 12 were caught this way.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/lean.jpg" src="../images/so101-slot-swap/lean.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, with the box drawn see-through. On the right the bar was placed 2 mm off on purpose: the hand is at the right height, and only closing the fingers shows that the bar leans.</figcaption></figure>

## Where it went wrong

### The first real run: shaking, then stuck in mid-air

The first run on the real arm did only half the job: pull the bar out and put it back. Standing next to it we saw two things. The arm shook all the time it held the bar, and the box shook with it. Then it stopped in mid-air with the bar in its grip.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/first.jpg" src="../images/so101-slot-swap/first.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first real run. Left: the wrist camera. Right: the height of the hand at the same moment. The shaking, the false alarm and the standstill are all in this clip.</figcaption></figure>

The standstill came from a check. The bar was already all the way in, but the program pressed down once more to feel whether something was holding it up. The base was not fixed, so it tipped, and the joint readings showed the hand about 7 mm lower. The program concluded there was nothing underneath, pulled the seated bar out again and stopped to wait for a person.

![During those two seconds it was the base that moved, not the desk](../images/so101-slot-swap/press-en.svg)

That check is gone. Whether the bar is in is now decided by the pinch after letting go.

### The shaking came from stop and go

The arm moved in tiny pushes then. Each step ended precisely, and together they made a stutter. From lifting to the bar being out took 13.1 seconds; the hand travelled 108 mm back and forth for nothing and stood still almost half the time.

We measured the joint friction again from that run's log: the shoulder and elbow had nearly three times what we had assumed. So the motion became continuous. The arm gets enough force to hold itself before setting off, adds the friction of the direction it is heading in ahead of time, and slows the whole path down when a joint falls behind. Lifting the bar out now took 2.5 seconds.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/shake.jpg" src="../images/so101-slot-swap/shake.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Two real runs side by side from the moment of gripping the bar, at real speed, replayed from the joint logs. On the left the bar is not out yet; on the right it is in and released.</figcaption></figure>

### The simulated elbow was too smooth

That same evening the real arm swapped the bar at the first try, and more than a hundred runs in simulation all succeeded. It looked fine.

The problem is that the real elbow is stickier than the simulated one. It takes about twice its sliding friction to get it moving, and then it jumps. The box shakes with it, and a half-inserted bar can come back out.

We made the simulated elbow just as sticky, drew the box, the friction, the camera tilt and so on at random within what the real arm may do (this is called [domain randomization](https://arxiv.org/abs/1703.06907)), and tested the version that had run on the 24th again: 23 successes out of 49.

Five things changed:

- The elbow no longer moves near the box; the shoulder and wrist do everything there.
- Before inserting, the arm pauses above the slot. The wrist camera sees the lower edge of the bar and the slot together and measures the offset.
- It first pushes in 4 mm, goes all the way only if the hand sank far enough, and otherwise lifts and looks again.
- If the box gets knocked away, it moves the bar aside and finds the box again with the overhead camera.
- The wrist camera gets pulled a few degrees off by its cable, so it is recalibrated after every grip.

Under the same random conditions the new version succeeded 416 times out of 416, and a swap went from 26.5 seconds to 17. It is the version that did the 30 unwatched rounds.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/wrist-look-en.jpg" src="../images/so101-slot-swap/wrist-look-en.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, same layout, equally sticky elbow. Left: the version from the 24th. Right: the current one. Top right: what the wrist camera sees.</figcaption></figure>

## What I make of it

**If the simulator is smoother than the arm, its success rate does not count.** The stickiness and play it leaves out will still break things on the real arm.

**Your own checks can fool you.** Pressing down was meant to make things safer, and it pulled a seated bar out. Before adding a check, think about what could fool it.

**What you can't see, touch.** A photo cannot tell that the bar leans; closing the fingers can.

**Not fixing the box led to a better method.** With the box taped down, rocking the bar to find the walls would have been enough, and the tape would have had to be redone at every new place. Without tape we got pushing and computing along the way.

## What's next

- **Let Gemini direct it.** It has not decided a swap on the real arm yet. Once connected, it gets a close-up of the box and the instruction, and answers which slot holds the bar and which one to move it to; if that disagrees with local recognition, the arm does not move.
- **New places and directions.** For now the box has to face the base or be turned clockwise; the counter-clockwise side is still closed.
- **Weigh the box and measure the mat.** How heavy the box is and how slippery the mat is are still guesses.

The next task is [[so101-ring-stack|putting rings onto a peg]].

## References and credits

- Liang et al., [Code as Policies: Language Model Programs for Embodied Control](https://arxiv.org/abs/2209.07753), ICRA 2023.
- Tobin et al., [Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World](https://arxiv.org/abs/1703.06907), IROS 2017.
- The 3D model of the arm in the videos is from [TheRobotStudio's SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) and Ekumen (Apache-2.0). Photos were read offline with Gemini Robotics-ER 2 preview; the simulator is MuJoCo.

<details class="more">
<summary>Details: the local program's rules, Gemini's permissions, the problem list and the data</summary>

#### One swap, step by step

Take a photo, grip the part of the bar that sticks out, lift it halfway, push the box a little, pull the bar out, move above the other slot, take a look to aim, insert, let go, close the fingers to check, and take another photo.

#### The rules of the local program

The rules are programs Claude wrote, not a learned model.

| Layer | Rules |
| --- | --- |
| Seeing | Where the box is, which way it faces, which slot holds the bar: find the box in the photo from the measured sizes; the slot with a shadow in it is the empty one |
| Deciding | Fixed program: move the bar to the empty slot |
| Moving | Push the box until the slot wall rests against the bar and track where it went from the joint readings; near the box the elbow does not move; above the slot the wrist camera measures the offset, then insert |
| Checking | Push in a little and see how far the hand sinks before going on; after letting go, rise just above the bar and close the fingers: fully in only if they close on nothing |
| Verifying | A new photo: the bar is in the target slot and the box moved no more than 25 mm |
| Guardrails | Same as in the first task |

![Sizes of the box and the bar, which I measured with calipers](../images/so101-slot-swap/size-en.svg)

![Push further than the play, and the slot wall comes to the bar](../images/so101-slot-swap/push-en.svg)

#### Gemini's permissions

Once Gemini is connected, it gets a close-up of the box with the contrast raised, the instruction and the results of the earlier steps, and answers which slot holds the bar, which one to move it to, and why. It does not touch the motion; if its answer disagrees with local recognition, the arm does not move.

The text given to it says explicitly that a grey rectangle is an empty slot, not a bar. It has not directed this task on the real arm yet.

#### Problems we ran into

| Problem | Fix |
| --- | --- |
| In simulation the box always stood in the same place, too easy | Random position and angle every time |
| The bar is as white as the box, invisible from above | No tape: look for the slot with a shadow |
| Gemini took the grey floor of the empty slot for the bar | Show it a close-up with raised contrast |
| The box stood too far for the arm to grip | Move it closer and draw the reachable area |
| With the box loose, no wall to feel and no slot to find | Don't tape it: push it, then compute where it went |
| Raising the arm would sweep into a box straight ahead | Photo first; don't move if the box is in the way |
| One end of the bar on the rim, yet the program reported success | Aim better and pinch after letting go |
| The arm stopped in mid-air with the bar | A check had misjudged; removed |
| The arm shook all the time, and so did the box | Feed forward friction and weight, move in one go |
| Three seconds of standing still above the box before gripping | Removed |
| The stickier real elbow jumped and pulled the bar out | Keep the elbow still near the box |
| No way to know the aim before inserting | A look through the wrist camera; lift and look again if it does not sink |

Two smaller traps showed up in simulation: the simulator's default settings let a gripped bar slowly tilt on its own, and with the box turned nearly sideways the program swapped left and right and put the bar outside the box.

#### Real arm: the first run and after the changes

| | First run (12:01) | After the changes (18:49) |
| --- | --- | --- |
| What it did | Pull out, put back in the left slot | Swap from left to right |
| From lifting to the bar being out | 13.1 s | 2.5 s |
| Wasted back-and-forth of the hand in that stretch | 108 mm | 10 mm |
| From gripping to fully in | 34 s | 8 s |
| Of that, standing still | 19 s | 2 s |
| After reaching the bottom | Misjudged, pulled out again, stopped for 2 minutes | Let go, check, confirm with a photo |
| How far the box ended up moving | 3 mm | 5 mm |

![Time from gripping to fully in, both real runs](../images/so101-slot-swap/time-en.svg)

Of the 26 seconds saved, two thirds come from no longer stopping, not from moving faster.

![Joint logs from the real arm: the path of the hand. The sawtooth on the left is the shaking](../images/so101-slot-swap/path-en.svg)

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/hero.jpg" src="../images/so101-slot-swap/hero.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first complete swap on the real arm. Left: the wrist camera. Right: the same moments replayed from the joint log, with the bar painted orange. 29 seconds from setting off to the confirming photo.</figcaption></figure>

#### Simulation comparison

The position and weight of the box, the friction of the mat, the stickiness of the elbow and the tilt of the camera are drawn at random each time, within what the real arm may do.

| | Version run on the 24th | Current version |
| --- | --- | --- |
| Successful swaps | 23 of 49 | 416 of 416 |
| In at the first try | not counted | 413 |
| Time per swap | 26.5 s | 17 s |
| Longest standstill | 3.6 s | 0.8 s |

With the box knocked 0.5 to 2.5 cm away while the bar hangs in the air, the arm found it again in 31 of 32 tries. Ten swaps in a row, eight sets of them, all succeeded. With the wrist camera unavailable, the overhead camera took over: 48 of 48.

While pushing, the box gets dragged 5 to 7 mm in all; the computed position is off by at most 0.8 mm, within the play.

![Simulation, 52 random layouts. Without tracking, every one would be off by 5 to 7 mm](../images/so101-slot-swap/drag-en.svg)

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/random.jpg" src="../images/so101-slot-swap/random.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, four random layouts side by side: different positions, angles and starting slots.</figcaption></figure>

![Simulation. From above, the right slot is all white; from the side, one bar is in and one leans](../images/so101-slot-swap/upview.jpg)

#### Where the box may stand

The box can be moved around, but not anywhere. The arm has to reach straight down, which works up to about 25 cm. Folded up, its fingers sit close to the desk and would sweep into anything straight ahead when raised, so it takes a photo first and does not move if the box is in the way.

![The allowed area drawn on a photo of the desk. Straight ahead is left out because raising the arm would sweep through it](../images/so101-slot-swap/area.jpg)

</details>
