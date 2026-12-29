---
title: Hands for Gemini (2): Align and Insert — a Bar into the Next Slot
date: 2026-12-25
---
# Hands for Gemini (2): Align and Insert — a Bar into the Next Slot

**Update (December 29):** the real arm has since done 30 unattended round trips between the slots, and all 30 succeeded. The text below is the record from when this was written.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/rounds30.jpg" src="../images/so101-slot-swap/rounds30.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Later, 30 round trips between the slots on the real arm: overhead camera, 30x speed. From about 0:42, the arm sets the white bar down on the table a few times: the bar had gone crooked, so the arm puts it down and grips it squarely again before carrying on.</figcaption></figure>

The second task: a white box with two slots side by side and a white bar standing in the left one. The arm has to pull the bar out and put it into the right one. The bar is as white as the box, there is only 1 mm of play on each side, and the box just stands on the desk, so it slides at the slightest touch.

From settling on a plan to the first complete swap on the real arm took 25 hours. This post starts with the method and the rules, then goes through the problems one by one: what each was, what caused it, and what fixed it.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/hero.jpg" src="../images/so101-slot-swap/hero.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first complete swap on the real arm. Left: the camera on the wrist. Right: the same moments replayed from the recorded joints, with the bar painted orange. 29 seconds from setting off to the photo that confirms it.</figcaption></figure>

## 1 Task and difficulties

The [[so101-cube-plate|previous post]] covers the first task, putting a red cube on a plate. There, a few millimetres off still counts as a success. Here it does not. Three things make it hard:

- **Hard to see**: the bar and the box are both white.
- **Tight**: the bar is 8 mm thick and the slot 10 mm wide, which leaves 1 mm on each side. After calibration the arm still lands 2 to 4 mm off.
- **The box runs away**: it is light and not fixed, and slides off as soon as a finger touches it.

![Sizes of the box and the bar, which I measured with calipers](../images/so101-slot-swap/size-en.svg)

![The real parts for the slot swap and the ring stacking. Top: the box with two slots and the white bar. Bottom: the post and rings from the stacking task.](../images/so101-slot-swap/parts-photo.jpg)

## 2 Method and rules

The overall approach is the same as in the first task: write the rules and get them working in simulation, measure a few numbers, let a fixed program decide on the real arm first, then hand over to Gemini. The details, including the harness around the model, are in the [[so101-cube-plate|previous post]]. This task has reached the third step: on the real arm the fixed program made the decision, and Gemini has only looked at photos offline.

The roles are the same too. A local program reads the photos, works out positions and drives the joints. Claude (Anthropic's AI) writes the code, runs the simulations and reads the data, and asks me before every power-up. I measure things, place the box and stand by the power switch.

"Zero-shot" again means no demonstrations and no trained model. The first run on the real arm did not work (section 7). After the way of moving and one check were changed, the first complete swap went in at once; the joint friction used for that change was measured from the log of the failed run.

One swap goes like this: take a photo, grip the part of the bar that sticks out, lift it halfway, push the box a little, pull the bar out, move above the next slot, take a look to aim, insert, let go, close the fingers once to check, and take another photo. Pushing the box and closing the fingers look unnecessary; the reasons follow below.

### 2.1 The rules of the local program

The rules are programs Claude wrote, not a learned model:

| Layer | Rules |
| --- | --- |
| Seeing | Where the box is, which way it faces, which slot holds the bar: find the box in the photo from the measured sizes; the slot with a shadow in it is the empty one |
| Deciding | Fixed program: move the bar to the empty one |
| Moving | Push the box until the slot wall rests against the bar and track where it went from the joint readings; near the box the elbow does not move; above the slot the wrist camera measures the offset, then insert |
| Checking | Push in a little and see how far the hand sinks before going on; after letting go, rise just above the bar and close the fingers: fully in only if they close on nothing |
| Verifying | A new photo: the bar is in the target slot and the box moved no more than 25 mm |
| Guardrails | Same as in the first task |

### 2.2 Gemini's permissions

Once Gemini is connected, it gets a close-up of the box with the contrast raised, the instruction and the results of the earlier steps, and answers which slot holds the bar, which one to move it to, and why. It does not touch the motion either; if its answer disagrees with local recognition, the arm does not move.

The text given to it says explicitly that a grey rectangle is an empty slot, not a bar (section 4 explains why). It has not directed this task on the real arm yet.

## 3 Summary of problems

| Problem | Fix |
| --- | --- |
| In the simulation the box always stood in the same place, which was too easy | Random position and angle every time |
| The bar is as white as the box and cannot be seen from above | No sticker: look for the slot with a shadow in it |
| Gemini took the grey floor of the empty slot for the bar | Show it a close-up with the contrast raised |
| The box stood too far away for the arm to grip | Move it closer, and draw the allowed area on a photo |
| With the box loose, the walls cannot be felt and the slot cannot be found | Don't tape the box down; push it along and work out where it went |
| The arm sweeps over a box right in front of it when it rises | Take a photo first, don't move if the box is in the way |
| One end of the bar sat on the rim and the program reported success | Aim better, close the fingers after letting go to check |
| The arm stopped in mid-air with the bar in its hand | One of the checks had raised a false alarm, so it was removed |
| The arm kept shaking and shook the box with it | Make up for friction and weight in advance, one continuous move |
| 3 seconds of pointless waiting above the box before gripping | Removed |
| The real elbow is stickier than in simulation and its jumps drag the bar out | Keep the elbow still near the box |
| Before inserting there was no way to tell whether the bar was lined up | Look once with the wrist camera; if it does not sink, lift and look again |

There were two smaller ones, both met in the simulation: with the default settings of the simulator, a bar held in the fingers slowly tilts by itself; and when the box stood almost crosswise, the program mixed up the left and the right slot and put the bar down outside the box.

## 4 Recognising an object of the same colour

The bar is as white as the box, and from above the two are one white area. The first idea was to put a small piece of blue tape on top of the bar and look for blue. Trying it without the tape first turned out to work.

The bar itself cannot be seen, but the empty slot can: its floor lies in shadow and is darker than the top of the box. Whichever slot is dark is the empty one. Switching off a few lamps made the shadow in the empty slot clearer. The program got all 5 real photos right.

![Close-ups of real photos. The empty slot is grey; next to the bar there is only a thin shadow](../images/so101-slot-swap/white.jpg)

Gemini had a try as well. On the plain photos it was right 5 times out of 6; once it took the grey floor of the empty slot for the bar. With the contrast of the close-up raised it was right both times, including the photo it had got wrong. From now on it only gets close-ups like these, and if Gemini and the local program disagree, the arm does not move.

## 5 Locating the slot when the box is loose

### 5.1 Failure of feeling for the walls

The first method was to rock the bar inside its slot: once it has touched both walls, the middle between them is where the slot is. That only works if the box stays put, so it could have been stuck down with double-sided tape. It was not: leaving it loose was the point, to make it harder, and the box also had to be moved around to try different places.

With the box loose the method was useless. When the bar pushes against a wall, the box goes along and the arm feels nothing. Out of 28 random layouts in the simulation, not one worked.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/loose.jpg" src="../images/so101-slot-swap/loose.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, same layout; the yellow frame marks where the box was. The old method waits for a wall to stop it, but the box turns along. The new one pushes the box and works out where it ended up.</figcaption></figure>

### 5.2 Aligning the box by pushing it

If the box slides, use that. Grip the bar and push it to one side, further than the play, and the wall of the slot is bound to end up against the bar. First push along the slot, then sideways. Once both directions touch, the position of the slot is known, and no force has to be felt.

![Push further than the play and the wall comes to the bar by itself](../images/so101-slot-swap/push-en.svg)

### 5.3 Tracking the position of the box

It does not end there. While the bar is being pulled out, the slightest sideways motion of the hand drags the box along again. Fortunately the box moves in a very simple way: as long as the bar does not touch a wall it stays, and when the bar touches, it goes along. The joints are read 50 times a second, so running through the path of the hand once tells the program where the box has ended up, without another photo.

In the simulation the box was dragged 5 to 7 mm in total, and the computed position was off by 0.8 mm at most, always within the play. The real arm agrees: run through the joint log of the complete swap, and the final position of the box differs from the photo by only 2 mm, and part of that is the error of the camera itself.

![Simulation, 52 random layouts. Without tracking the error is 5 to 7 mm every time](../images/so101-slot-swap/drag-en.svg)

On the same 28 layouts, the new method succeeded every time. Position and angle are random in every one of them; at first the box always stood in the same place, and that was too easy.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/random.jpg" src="../images/so101-slot-swap/random.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, 4 random layouts at once. Position, angle and starting slot are all different.</figcaption></figure>

### 5.4 Where the box may stand

The box can be moved around, but not anywhere. The arm has to reach straight down, which works up to about 25 cm; the first time the box stood 27 cm away, and the arm could not grip the bar.

Also, when the arm is folded its fingers are close to the desk, and as it rises they sweep over whatever stands right in front. So it takes a photo first, and if the box is in the way it does not move and asks for the box to be shifted.

![The allowed area drawn on a photo of the desk. The part straight ahead is left out because the rising arm sweeps over it](../images/so101-slot-swap/area.jpg)

## 6 Tilting during insertion, and how to check

### 6.1 One end of the bar on the rim

With only 1 mm of play, a bar that is slightly off target ends up with one end on the rim of the slot. The hand keeps pushing down and the bar tilts between the fingers. The hand reaches the right height, so the program believes the bar is in. In the simulation it reported success that way.

Photos do not help either. In the simulation the bar was placed 2 to 3 mm off target on purpose, 12 times. It ended up leaning every time, and going by the photo the program took 7 of them for properly inserted.

![Simulation. From above, the right slot is a white area both times; from the side, one bar is fully in and the other is leaning](../images/so101-slot-swap/upview.jpg)

### 6.2 A touch after letting go

Two changes. The first is better aim: the hand stops above the slot, works out from the joint readings where the bar will land, and shifts a little if that is too far off. For the last few millimetres only the shoulder joint turns, so the hand follows a fixed arc and no other joint can pull it aside.

The second is one more touch after letting go: the hand rises to just above the bar and closes its fingers. If the bar is fully in, they close on nothing. A leaning bar sticks up higher and is always caught. All 12 from the test above were.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/lean.jpg" src="../images/so101-slot-swap/lean.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, with a transparent box. On the right the bar is 2 mm off on purpose: the hand is at the right height, and only closing the fingers shows that the bar is leaning.</figcaption></figure>

## 7 False alarm and shaking in the first real run

The first run on the real arm was at noon on December 24. To be on the safe side the program only practised half of it: pull the bar out and put it back into the same slot. Standing next to it showed two things. From the moment it had gripped the bar the arm kept shaking, and the box shook with it. Then it stopped in mid-air with the bar in its hand and did not move any more.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/first.jpg" src="../images/so101-slot-swap/first.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first real run. Left: the camera on the wrist. Right: the height of the hand at the same moment. The shaking, the false alarm and the standstill are all in here.</figcaption></figure>

### 7.1 False alarm caused by a tipping base

First, the standstill. By then the bar was in fact fully in, but the program had one more check: press down a little further and see whether something underneath holds. With the floor of the slot in the way, the hand should not go any lower.

But the base is not fixed. Under pressure it tips, and the joint readings then say that the hand is about 7 mm lower. The program concluded that there was nothing underneath, pulled the perfectly inserted bar out again, and stopped to wait for a person.

The overhead photos of those two seconds showed that the base had moved by about 0.7 mm while the mark on the desk had not moved at all, and as soon as the pressure was off, the base went back.

![Log of the real arm. During the two seconds of pressing, it is the base that moves, not the desk](../images/so101-slot-swap/press-en.svg)

In the previous post, pressing a finger on the desk went wrong in the same way: the base tips, so the readings cannot tell whether something is underneath. The check is gone. Whether the bar is fully in is now decided by the touch after letting go.

### 7.2 Shaking caused by stop-and-go motion

Now the shaking. At that time the arm moved in many tiny pushes. Each one ended exactly where it should, but together they were stop and go. According to the log, going from the first lift to the bar being out took 13.1 seconds, the hand wasted 108 mm going back and forth, and it stood still for almost half of the time.

The joint friction was measured again from this log; in the shoulder and elbow it was almost three times the earlier estimate. That led to one continuous motion: before it starts, the arm already pushes hard enough to carry its own weight; it makes up for friction in whichever direction it is about to go; and if one joint falls behind, the whole path slows down and waits. Lifting, pushing the box and pulling out became a single move.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/shake.jpg" src="../images/so101-slot-swap/shake.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Two runs of the real arm side by side from the moment of the grip, in real time, replayed from the joint logs. The left one has not even pulled the bar out when the right one has inserted it and let go.</figcaption></figure>

![Joint log of the real arm, the path of the hand. The teeth on the left are the shaking](../images/so101-slot-swap/path-en.svg)

## 8 Real-arm comparison before and after the changes

The next real run was in the early evening of December 24, this time not half of it but the complete swap: out of the left slot and into the right one. It went in at the first try.

| | First run (12:01) | After the changes (18:49) |
| --- | --- | --- |
| What it did | Pulled the bar out, put it back into the left slot | Moved it from the left slot to the right one |
| From lifting to the bar being out | 13.1 s | 2.5 s |
| Wasted back and forth of the hand on that stretch | 108 mm | 10 mm |
| From the grip to fully in | 34 s | 8 s |
| of which standing still | 19 s | 2 s |
| After that | False alarm, pulled out again, stood still for 2 minutes | Let go, checked, confirmed with a photo |
| How far the box had moved in the end | 3 mm | 5 mm |

![Time from the grip to fully in, in two runs of the real arm](../images/so101-slot-swap/time-en.svg)

Two thirds of the 26 seconds saved come from no longer stopping, not from moving faster.

The log of that run showed three more things to smooth out. Before gripping, the hand waited above the box for 3 seconds for no reason. Setting the force that carries the arm before it starts avoids a small hitch. And the bar can go straight down, with some wiggling only when it gets stuck. All three have been changed, but so far only tested in the simulation, where all 112 runs succeeded. That simulation had too smooth an elbow, though (section 9).

## 9 Redoing the insertion with the real elbow's friction

### 9.1 The problem

The real elbow is stickier than the simulated one was: it takes about twice the sliding friction to start moving, and it jumps when it does. A jump next to the box shakes the box and drags a half-inserted bar back out. So the simulated elbow was made as sticky as the real one, and the box, the friction, the camera angle and so on were all drawn at random within what the real arm may do. The version that ran on the real arm on December 24 then succeeded in only 23 of 49 runs.

### 9.2 What changed

- **The elbow stays still near the box.** From going down to the bar until lifting after letting go, the shoulder and wrist do all the work, and the hand leans a few degrees. When the elbow needs a new angle, it gets it in free air above the box.
- **Look before inserting.** The hand stops 3 mm above the slot. The wrist camera sees the lower edge of the bar and the slot in the same picture, so the offset can be read directly and corrected before going down.
- **Go down a little and see how far the hand sank.** Push in 4 mm: if the hand has sunk more than 2.4 mm, both ends are in and it carries on to the bottom; otherwise it lifts, looks again, up to 4 times.
- **If the box has been knocked away,** move the bar aside and find the box again with the overhead camera.
- **Recalibrate the camera every time.** The cable bends the wrist camera by 2 to 4 degrees, so after every grip, while the bar is still standing in its slot, it is calibrated once more.

### 9.3 Results in simulation

The position and weight of the box, the friction of the mat, the stickiness of the elbow and the bend of the camera are drawn at random for every run, within what the real arm may do.

| | The 24 December version | The current version |
| --- | --- | --- |
| Swaps that worked | 23 of 49 | 416 of 416 |
| In at the first try | not counted | 413 |
| Time per swap | 26.5 s | 17 s |
| Longest pause | 3.6 s | 0.8 s |

With the box knocked 0.5 to 2.5 cm away while the bar hangs in the air, the arm found it again 31 times out of 32. Ten swaps in a row, 8 such sets, all succeeded. Without a usable wrist camera it falls back to the overhead camera: 48 out of 48.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/wrist-look-en.jpg" src="../images/so101-slot-swap/wrist-look-en.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, the same layout and the same sticky elbow. Left: the version that ran on the real arm on 24 December. Right: the current one. Top right of each: what the wrist camera sees.</figcaption></figure>

The new motion has not run on the real arm yet.

## 10 Discussion

- **Not fixing the box led to a better method.** With the box taped down, rocking the bar to find the walls would have been enough, but it would need new tape every time the box moves. Leaving it loose is what led to pushing it along and working out where it went.
- **Passing the program's own test does not mean it looks right.** Every step ended where it should, and together they shook. Standing next to the arm, you see it at once.
- **Checks can be wrong too.** Pressing down once more was meant to make things safer, and it pulled out a bar that was already in. Before adding a check, think about what could fool it.
- **What you cannot see, touch.** A photo cannot tell a leaning bar from a straight one. Closing the fingers once can.
- **A simulation smoother than the real arm gives success rates that don't count.** Tested with the real stickiness and friction, the version that had looked fine succeeded less than half the time.

## 11 Limitations and future work

- When this was written, the real arm had done the complete swap only once, and it worked. Swapping back from right to left, other positions, other angles and several swaps in a row had not been tried yet. It has since done 30 unattended round trips, all successful.
- The weight of the box and the friction of the desk mat are estimates, not measurements; the simulation draws them at random within a range.
- The new motion of section 9 has not run on the real arm yet.
- The box has to face the base or be turned clockwise. Turned the other way, the wrist would have to twist to its other side, and I have not checked yet whether the camera cable is long enough for that.
- Gemini has not directed this task on the real arm yet.

The plan at the time was to run the new motion once on the real arm with the box in a new place, then several swaps in a row, and then let Gemini decide.

The third task is in the next post: [[so101-ring-stack|putting rings on a peg]].

The 3D model of the arm in the videos comes from [SO-ARM100 by TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100) and Ekumen (Apache-2.0). The offline photo tests used Gemini Robotics-ER 2 (preview), and the simulations run in MuJoCo.
