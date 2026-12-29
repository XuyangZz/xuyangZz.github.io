---
title: Hands for Gemini (3): Thread and Set Upright — the Tower of Hanoi
date: 2026-12-26
---
# Hands for Gemini (3): Thread and Set Upright — the Tower of Hanoi

A peg, a flat ring and a tall ring on a desk. The arm has to put the big one on first, then the small one. There is half a millimetre of play on each side of the post, and the arm itself is off by two or three.

We started on the code at 8 p.m. on December 24, and at 8 the next morning the real arm put both rings on for the first time. Only the recording showed that the tall ring had been partly luck. After the motion was changed, the real arm did it twice more in the early morning of December 26, both rings on each time, the second time with Gemini in charge.

From that afternoon the arm did it over and over on its own: rings on, rings off, lay them out somewhere else and start again. By the evening it had run 36 cycles, 31 of them complete. Early on December 27 it learned one more thing: when a part falls over, it stands it up again and carries on.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/hero.jpg" src="../images/so101-ring-stack/hero.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first time the real arm put both rings on, at real speed, about 1 minute. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

## 1 Task and difficulties

This is the third of three tasks, and the roles are the same as in [[so101-cube-plate|the first one]]: Gemini looks at photos and decides the next step, a local program does the moving, Claude writes the code, runs the simulations and reads the data, and I set things out, measure them and stand by the power plug.

![Section through the three parts, in millimetres, measured by me. The hole is 10, the post 9, which leaves 0.5 on each side](../images/so101-ring-stack/parts-en.svg)

![The real parts for the slot swap and the ring stacking. Top: the box with two slots and the white bar. Bottom: the post and rings from the stacking task.](../images/so101-slot-swap/parts-photo.jpg)

Three things make it hard:

- **Little play.** 0.5 mm on each side, while the arm is off by 2 to 3 mm.
- **Nothing is fixed.** Peg and base together weigh perhaps a dozen grams. A touch tilts them, a push sends them off.
- **The last step is out of sight.** Once the ring is over the post, the hand hides it from the camera above, so nobody can see whether the ring is on.

## 2 Method and rules

The overall approach is the same as in [[so101-cube-plate|the first task]]: write the rules and get them working in simulation, measure a few numbers, let a fixed program decide on the real arm first, then hand over to Gemini. This task went through all four steps.

"Zero-shot" again means no demonstrations and no trained model. In the first complete run both rings went on at the first try, but the tall one was partly luck (section 6). After the motion was changed there were two more runs; both rings went on each time, with one ring needing a second try in each (sections 9 and 10). Running many cycles in a row and standing fallen parts up are covered in sections 11 and 12.

### 2.1 The rules of the local program

The rules are programs Claude wrote, not a learned model:

| Layer | Rules |
| --- | --- |
| Seeing | Fit outlines of the measured sizes; the parts are all white, so on a green mat they are found as "not green enough" and "brighter than the surroundings"; parts lying down or standing on edge are fitted too |
| Deciding | Fixed program: flat ring first, then tall; a photo check after each; if something has fallen, rolled away or stands too close, tidy up first |
| Moving | Tilt the ring 38 degrees, bring the low edge about 3 mm below the top of the post, pull outward from the inner side while swaying left and right; level it and lower it almost without force |
| Letting go | The ring is at least 4.5 mm down the post (if nothing is touched on the way, it goes on to 6.5 mm), the wrist camera sees the top of the post inside the hole, and the front feet of the arm's base have not moved in the overhead photo; then close on nothing to confirm it dropped |
| Verifying | A new photo: the ring is on the peg, in the right order |
| Tidying up | Pinch a fallen part, tip it up and let go so that it stands up on its own (section 12) |
| Guardrails | Same as in the first task; stop and ask after two failures in a row |

The check on the base feet was added just before the run directed by Gemini; the wrist camera check and the tidying up came later, with the repeated runs.

### 2.2 Gemini's permissions

With Gemini, only the "deciding" layer changes. It gets a photo of the part of the desk the arm can reach (cut out and enlarged), the instruction "put both rings on the peg, the big one at the bottom, the small one on top" (given in Chinese), a description of what the peg and rings look like from above, and the results of the earlier steps.

It hands back what it sees, which rings are already on the peg, the next step (stack a ring, done, ask for help), a point for the ring and one for the peg, and a reason. What it says is on the peg has to agree with local recognition, and both points have to be within 28 pixels (about 22 mm) of where local recognition found the parts. Otherwise the arm does not move. The motion is not its business either.

In this task the order is already written in the instruction, so it has very little to decide. The program around the model is its harness (why that word applies is in the [[so101-cube-plate|first post]]).

The repeated runs and the tidying up are decided by the local program alone; Gemini takes no part in them.

## 3 Summary of problems

| Problem | Fix |
| --- | --- |
| Held right above the post and released, the ring went on 8 times out of 40 | Tilt the ring and scoop the post up with the low edge of the hole |
| The post gets pulled askew and the ring will not go down | Pull back 4 mm and let the post stand up |
| The ring ends up beside the post, and the program says it is on | Never push down unless the previous move has finished |
| In real photos part of the tall ring is missing, so it is not recognised | Go by brightness where the mat reflects light |
| Positions from the photo are 3 mm further out than the hand | Let the arm measure this itself and correct it |
| Pushing down tips the arm's base, and the program thinks the ring has arrived | Stop pushing, let the ring drop |
| The base was bolted down in simulation, so nothing ever went wrong there | Let the simulated base just stand on the desk too |
| Taking the rings off dragged the peg over | Grip the base instead |
| Photo and arm disagree on the left-right scale | Measure the scale in the self-calibration too |
| A fallen part meant stopping to wait for a person | Let the arm stand it up |
| A fallen stack would not stand up | Turn the wrist 180 degrees so that the camera faces outward |

Two rules held throughout: none of the parts may be fixed, and every move of the real arm is recorded by both cameras. The recordings were meant for these posts and turned out to be the main way of finding out what was wrong.

## 4 Getting a ring on despite aiming errors

### 4.1 Success rate of releasing right above the post

The most direct way is to hold the ring right above the post and let go. Out of 40 tries in simulation, it went on 8 times. Nothing worked beyond an error of 1.3 mm, and the median error was 1.9 mm.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/straight.jpg" src="../images/so101-ring-stack/straight.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation. The hole is off by 1.9 mm; the ring lands on top of the post and slides off.</figcaption></figure>

### 4.2 Scooping with a tilted ring

If the arm cannot aim that well, it should not have to. The answer is to tilt the ring by 38 degrees, bring its low side 3 mm below the top of the post, and pull it outward from the inner side of the post while swaying left and right. The low edge of the hole works like half a cup: the post can be off by a few millimetres and still gets scooped in. Then the ring is levelled.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/scoop.jpg" src="../images/so101-ring-stack/scoop.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The same motion with the flat ring: simulation on the left, the wrist camera of the real arm on the right. When the post comes up through the hole, it has been caught.</figcaption></figure>

The angle was found by trying. At 25 degrees, with the hand 1 mm too high or too low, 92% of the tries worked. At 38 degrees even 1.5 mm made little difference.

### 4.3 Jamming caused by a leaning post

By the time the ring is level, the post has usually been pulled askew and the ring will not go down. At first the flat ring went on at the first try in only 30 out of 56 cases.

One small move fixed it: if the ring will not go down, pull back 4 mm. The post stands up by itself and the ring slides down. The same 56 cases became 55.

### 4.4 False success at the right height

How does the program know that the ring is on? By height. It can work out how high the ring should be at the bottom, and it only lets go if that matches.

In one set of simulations, made harder on purpose, the joints were 40% stickier than the real ones. The scooping move got stuck halfway with the ring still on the inner side of the post. The program did not notice and pushed down as usual. The tall ring landed beside the post, on top of the flat ring, and the top of the flat ring is exactly where the tall ring belongs. The program measured the height, found that it matched, and let go.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/fake.jpg" src="../images/so101-ring-stack/fake.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>A false success in simulation. The ring is beside the post but at just the right height, and falls over as soon as it is released.</figcaption></figure>

Now every part of the motion has to be confirmed as finished; if not, the hand lifts and starts over. On the same hard cases, successes went from 4 out of 13 to 12, and false successes from 2 to 0.

By 1 a.m. on December 25, with random layouts and aiming 2 mm off, 50 sets had gone through with all 100 rings on at the first try. Time for the real arm.

## 5 First runs on the real arm

### 5.1 A ring missed because of a shiny mat

The first step on the real arm was just a photo, with the arm at rest. The flat ring and the peg were recognised, the tall ring was not.

The parts are white and the mat is green, so the program looks for places that are "not green enough". But the mat next to the tall ring was reflecting light and looked grey, almost as white as the ring. With one more rule, "much brighter than its surroundings", the tall ring was complete.

![Left: the real photo. Middle: the old rule, with a large part of the tall ring missing. Right: with brightness added](../images/so101-ring-stack/glare.jpg)

### 5.2 Systematic offset between photo and hand

Before the real thing came two small exercises: pick up the flat ring and put it back; pick it up, hold it above the peg for two seconds, and put it back. Both went smoothly, except that each time the ring ended up about 3 mm further out than before.

![Picked up and put back: two real photos in turn, the yellow line stays put](../images/so101-ring-stack/offset.gif)

So positions worked out from the photo are 3 mm further out than where the hand really goes. With the same offset in simulation, 28 rings still all went on at the first try, so we made a note of it and left it alone for the moment.

### 5.3 The first complete run

At 8:16 a.m., with me standing by the power plug, the arm put both rings on, each at the first try. From lifting off to folded up it took 63 seconds, and the photo check passed too.

![Before, after the flat ring, after the tall ring. The yellow circle is where the peg stood at the start](../images/so101-ring-stack/photos.jpg)

But after the tall ring the peg stood almost 3 cm away from where it had been. The flat ring had moved it by less than 1 cm.

## 6 Misjudgement caused by a tipping base

### 6.1 What looked wrong in the recording

Going through the tall ring's part of the video frame by frame showed three things:

- Just before the hand let go, a piece of the post was still showing below the tall ring. It was not down at all.
- The ring had slid about 1 cm upward between the fingers.
- The hand pressed and shook on the spot for more than 6 seconds. The whole arm leaned back and sprang forward again when the fingers opened.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/tip.jpg" src="../images/so101-ring-stack/tip.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The real arm at real speed. On the left the yellow lines stay put: the arm leans back, then springs forward when it lets go. On the right the tall ring slides up between the fingers and only drops once they open.</figcaption></figure>

### 6.2 Readings against the true height

The tall ring had caught on top of the post, and the program kept pushing. The arm's base only stands on the desk. With the hand stretched out, pushing down with two or three newtons is enough to tip it up at the front. The joints keep turning all the same, and since the program works out the height from the joints, it believed the hand was going down.

![Log of the real arm. The blue line is measured from the video: the closer the camera, the larger the base of the peg looks. After letting go, the two lines agree again](../images/so101-ring-stack/height-en.svg)

According to the joints the hand had gone down 24 mm, exactly the height for "all the way down", so the program let go. In fact it had gone down 8. The ring dropped by itself once the fingers opened, and the jolt knocked the peg almost 3 cm away.

The base had already tipped once, during the calibration for the first task, and the lesson then was not to press so deep. This was the same trap again, in a different motion.

### 6.3 Differences between simulation and the real arm

None of the hundred or so simulated runs had ever complained, because the simulated base was bolted down and could not tip however hard the arm pushed.

With the base just standing on the desk, tipping at about 3 newtons, and fingers a little more slippery, the problem showed up at once. The same old motion now got only 76 of 100 rings on at the first try, and the base tipped by up to 11.5 degrees, as far as the simulation allows.

## 7 Changes to the motion

This section and the next were first checked in simulation and went onto the real arm on December 26 (section 9).

### 7.1 Letting go so that the ring drops by itself

People do not press down hard to put a ring on a peg either. Once the hole is over the post, the fingers open a little and the ring falls to the bottom by itself. Then the hand rises above the ring and closes on nothing. Only if there really is nothing between the fingers does the ring count as down.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/pair.jpg" src="../images/so101-ring-stack/pair.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, same layout, photo positions 3 mm too far out in both. Top: the old motion. Bottom: the new one. The number at the top left is how far the base has tipped.</figcaption></figure>

### 7.2 Telling friction from contact

Before the fingers open, the program has to be sure that the hole really is over the post. The trouble is that lowering takes effort against friction, resting on something takes effort too, and the friction is different every time.

The answer is to compare the arm with itself. Before scooping, the hand comes down 8 mm through free air anyway, so the effort it takes there becomes the reference. Whatever comes on top of that later is the force of resting on something. At a third of what it takes to tip the base, the arm stops.

And if it is resting on the post? It lifts and tries again at a few spots within about 3 mm, the way you would feel around for a hole.

### 7.3 Before and after the change

The same 50 layouts, including a wrist 1 degree off, photo positions 3 mm too far out, and joints that are stickier or smoother than usual:

![100 rings in simulation. With the old motion 2 did not go on; with the new one 3 needed a retry](../images/so101-ring-stack/outcomes-en.svg)

| | Old motion | New motion |
| --- | --- | --- |
| Both rings on | 49 sets | 50 sets |
| On at the first try | 76 rings | 97 rings |
| Base tipped by more than 1 degree | 7 sets | 2 sets |
| Largest tilt of the base | 11.5 degrees (limit of the simulation) | 2.0 degrees |

## 8 Self-calibration of photo and hand

The 3 mm offset should go as well. The base is not fixed, so one bump and the calibration is out of date, and repeating the whole calibration every time is too much trouble.

So the arm measures it by itself: it puts the flat ring down in empty spots 6 times, takes a photo each time, and compares where the hand thought it was with where the photo shows it. Closing the fingers only centres the ring along the direction they close in, so every other time the wrist is turned by 60 degrees, which covers both directions. It takes about a minute and a half, nobody has to touch anything, and all three tasks can use the result. Running many cycles later turned up a left-right scale difference as well (section 11.3).

![Simulation, with photo positions set 3 mm too far out and 2 mm to the right on purpose. Blue dots: where the hand thought it put the ring. Arrows point to where the photo shows it, 10 times enlarged. Grey circles: the peg and the tall ring](../images/so101-ring-stack/aim-en.svg)

## 9 The second real run

At 5:50 a.m. on December 26 the arm first calibrated itself: all 6 put-downs agreed, the photo positions turned out to be 1.9 mm too far forward and 1.8 mm too far left, and the calibration was corrected.

Then came a full run with the new motion, decided by the fixed program, 74 seconds. The flat ring went on at the first try. The first time, the tall ring stopped about 6 mm below the top of the post. It was already on the post by then, but the program took it to be resting on top, lifted it, searched around and got it on at the second try. The base never tipped.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/second-run.jpg" src="../images/so101-ring-stack/second-run.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The second real run, with the new motion, at real speed. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

## 10 Gemini directs the real arm

An hour later the decisions went to Gemini, with the same motion as before. Just before this run one more check was added: an overhead photo before and after lowering, looking at the front feet of the arm's base. If they have moved, the ring is resting on top of the post and the fingers must not open.

Gemini was called 3 times and was right every time:

| Call | What it saw | Decision | Reason |
| --- | --- | --- | --- |
| 1 | The peg is empty, both rings on the table | Stack the flat ring | The task wants the large ring at the bottom, so the flat ring goes first |
| 2 | The flat ring on the peg, the tall ring on the table | Stack the tall ring | The flat ring is on; now the tall one goes on top |
| 3 | Flat ring below, tall ring above | Done | Both rings are on the peg in the correct order |

The four points it gave were 0.7 to 3.7 mm from local recognition, within the limit.

Both rings ended up on the peg, 102 seconds in all. The flat ring did not go on at the first try: the scoop missed, the ring rested on top of the post and turned about 25 degrees between the fingers. The base had not tipped and the hand had gone down, so the program let go, but the ring did not fall. Closing on nothing caught this; the program put the ring back on the desk and picked it up again, which cost about 25 seconds. The tall ring went on at the first try, and the base never moved.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/gemini-run.jpg" src="../images/so101-ring-stack/gemini-run.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The run directed by Gemini, at real speed. The pause of a few seconds in the middle is Gemini looking at the photo to decide the next step. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

Compared with the run without Gemini, each decision costs about 5 seconds more of waiting. The movements come from the same program, so they look just as smooth.

## 11 Failures in repeated runs

One success does not tell skill from luck; that takes many runs in a row. So the arm got one more step: after stacking, it takes the tall ring and then the flat ring off by itself, puts them down in empty spots, and starts the next cycle.

Nobody was standing by the power plug this time, so a few more guards went in: if a servo reaches 52 °C, the arm folds up and rests until it has cooled to 44 °C; if 3 cycles in a row fail to get the rings on, a ring will not come off or a photo cannot be read, it parks and waits for a person.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/cycle.jpg" src="../images/so101-ring-stack/cycle.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>One complete cycle at real speed: both rings on, then off again and laid out. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

### 11.1 Results of 36 cycles

From the afternoon into the evening of December 26 the arm ran 36 cycles. 31 were complete, with one stretch of 21 in a row without any trouble, and nobody touched the desk. Putting both rings on took about 50 seconds, taking them off about 45. After recalibrating, the flat ring went on at the first try 27 times out of 28, the tall ring 21 times out of 27. The hottest servo reached 44 °C.

A fixed program decided the order, not Gemini: 30 cycles would have needed 90 calls, more than the free limit of 20 a day.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/cycles31.jpg" src="../images/so101-ring-stack/cycles31.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The 31 complete cycles at 40 times the speed, seen from above. The number at the top left is the cycle.</figcaption></figure>

### 11.2 Five failures

| Failure | Fix |
| --- | --- |
| One corrupted packet on the serial line stopped the whole program | Ask again; only 8 bad packets in a row count as a lost connection |
| The flat ring ended up standing on its edge, like a coin | Push it over |
| Gripped too high when taking rings off, the peg was dragged over | Grip the base |
| The hand pressed on the mat while dragging, and the peg did not arrive | Don't press down; check with a photo after the drag |
| The flat ring was let go without being on the post and rolled aside | Check once more before letting go |

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/fails.jpg" src="../images/so101-ring-stack/fails.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Three of them at twice the speed: 1, the flat ring is let go without being on the post and rolls aside; 2, the flat ring ends up on its edge; 3, the peg is dragged over while the rings are taken off. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

The check added after the last one measures, with the wrist camera, how far the top of the post is from the centre of the hole. In all 63 releases on the real arm on December 26 where the ring really was on, it was within 6.1 mm; in the one where it was let go without being on, 7.6 mm. Now the arm does not let go above 9 mm (6.8 mm if the ring is not all the way down yet).

### 11.3 Left-right scale between photo and arm

The success rate went up mostly thanks to recalibrating. The self-calibration of section 8 only measures how far everything is shifted. Running many cycles showed that sideways, the distances in the photo and those of the arm also differ by about 1.6%. Near the middle this hardly matters; with the ring and the peg on opposite sides it adds up to about 4 mm, and the scoop only tolerates 2 to 3.

Calibration now puts the flat ring down in 9 places and measures shift, rotation and sideways scale together, in about 3 minutes.

## 12 Standing fallen parts back up

The peg only stands on the desk, so one brush and it falls. Until then the arm could only stop and wait for a person.

### 12.1 How it stands them up

Two fingers holding a part can only turn it the way the hand turns, so it takes two steps. First, with the fingers pointing straight down, pinch the lying part and turn the wrist so that it lies along the direction of the arm. Then pinch it again with the hand tilted and move along the arm while tilting the other way, so that the part turns by about 60 degrees with its base pointing down. When it touches the desk, let go. Its own weight does the rest: a tall ring leaning less than 36 degrees, or a peg leaning less than 53, stands back up.

The other cases have their own way: a flat ring standing on its edge gets pushed over; a ring that rolled far away, or a peg pushed out of reach, is pinched with the hand leaning forward and brought back; if parts stand too close for the fingers, one ring is moved to an empty spot. Only when the same thing fails twice in a row does the arm stop and wait.

### 12.2 Simulation and the first real try

When this went into the project, 270 random messes in simulation, with things knocked over or rolled away, were all tidied up, and never was one reported as done when it wasn't. In repeated runs with things knocked over between cycles, all 70 cycles carried on and 69 were complete.

On the real arm, on the morning of December 27: with the tall ring and the peg both lying down, the arm recognised them and stood up first the ring, then the peg, 154 seconds in all. The ring went up at the first try; the peg was first put down 20 degrees off and had to be turned once more.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/tidy.jpg" src="../images/so101-ring-stack/tidy.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first automatic tidy-up on the real arm, at 3 times the speed: the tall ring first, then the peg. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

### 12.3 A fallen stack that would not stand up

Next, with both rings on, the arm knocked the whole stack over itself. The first version tried to pull the rings off one by one. On the real arm it gripped and put down again and again for about 6 minutes, until it was stopped.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/stack-fail.jpg" src="../images/so101-ring-stack/stack-fail.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first way of handling a fallen stack, at 10 times the speed: grip the tall ring and pull, fail, put it down and try again.</figcaption></figure>

So instead it now grips the tall ring and stands up the whole stack, base and flat ring included. The stack's centre of gravity is low, so from about 20 degrees off upright it stands by itself. The first two tries still failed: in the recording the hand, after gripping, moved 2 or 3 cm inward and stopped; the rest of the motion never happened, and the program let go without checking.

What stopped it was the wrist camera. With the camera on the inner side of the hand, moving inward runs it into the arm's own base. Turning the wrist 180 degrees, so that the camera faces outward, lets the hand come about 4 cm further in. Two changes followed: the camera faces outward while things are stood up, and every part of the motion is checked for having finished; if not, the fingers stay closed. On the next real try the fallen stack stood up at once, with both rings still on the peg.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/stack-up.jpg" src="../images/so101-ring-stack/stack-up.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>After the change: a fallen stack stood up at the first try, at real speed. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

## 13 Discussion

- **Watch the recording even when it worked.** The rings were on and the photo check passed. Judged by the result alone, the first run was a success. The flaws were all in how it got there.
- **What the simulation lacks, it cannot warn about.** In the first task it lacked the friction of the joints, this time a base that can tip.
- **Joint readings assume that the base stays put.** When it does not, they raise no error; they just give a wrong number. Something else has to check them.
- **If force is not needed, don't use it.** Gravity is quite enough to take a ring to the bottom.
- **Only many runs show what one run cannot.** The corrupted packet and the difference in scale only turned up after dozens of cycles.
- **Never failing is hard; cleaning up after a failure is more realistic.**
- **What the simulation does not draw still gets in the way.** The camera running into the arm's base is one example.

## 14 Current state and future work

- The real arm ran 36 cycles in one day, 31 of them complete (section 11).
- It has stood up a tall ring, a peg and a whole stack on its own on the real arm. Repeated runs with things knocked over are not reliable yet: once the flat ring rolled more than 40 cm away, out of reach; once it jammed while putting the flat ring on and the arm kept pushing down, and was stopped.
- Two changes are under way, so far only in simulation: every downward move is limited in force; and when a ring misses, instead of putting it down and gripping it again, the arm looks with the wrist camera and tries again on the spot.
- Gemini has not directed the repeated runs or the tidying up yet.

Next, the changes go onto the real arm, with many cycles and things knocked over on purpose, and then Gemini directs several runs in a row.

For now there is only one peg. The real Tower of Hanoi needs three, with rings moving back and forth between them. That is for later.

The 3D model of the arm in the videos comes from [SO-ARM100 by TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100) and Ekumen (Apache-2.0). The decisions were made by Gemini Robotics-ER 2 (preview), and the simulations run in MuJoCo.
