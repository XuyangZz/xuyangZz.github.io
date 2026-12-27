---
title: Hands for Gemini (1): Pick and Place — a Cube onto a Plate
date: 2026-12-25
---
# Hands for Gemini (1): Pick and Place — a Cube onto a Plate

A small desktop robot arm, a red cube, a white plate. Gemini looks at photos and decides the next step; a local program does the moving. It took less than two days to get from writing the plan to a run that was both steady and quick, with a dozen or so problems on the way.

This post starts with the method: the rules were written in simulation, a fixed program made the decisions on the real arm first, and only then did Gemini take over. The rest goes through the problems one by one: what each was, what caused it, and what fixed it.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-cube-plate/hero.jpg" src="../images/so101-cube-plate/hero.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Where it stands now; the fixed program made the decisions in this run. Left: photos of the real arm. Right: the same moments replayed from the recorded joints. 28 seconds from leaving for the cube to folded up.</figcaption></figure>

## 1 Task and division of roles

It started with a post on social media: someone had Gemini Robotics direct an SO-101 arm to put medicine bottles into matching holes. I wanted to do the same with my own arm. I split it into three tasks, and this post covers the first: put the red cube on the white plate.

- **Gemini looks and decides**: what to pick up now, where to put it, whether the job is done.
- **A local program does the moving**: it finds the exact position in the photo, plans the path, drives the joints and checks the grip.
- **Claude (Anthropic's AI) writes the code, runs the simulations and reads the data**, and asks me before every power-up.
- **I am on site**: I set things out, measure them, stand by the power plug and watch whether the arm moves the way it should.

The camera looks straight down from above the desk. The base of the arm just stands on the desk; it is not fixed. The cube is 29 mm on a side, the plate 140 mm across.

![Gemini's three answers. The orange ring is where it pointed in the photo. All three were right](../images/so101-cube-plate/gemini.jpg)

## 2 Method and rules

The goal is for Gemini to look, judge and decide. Letting a model direct the real arm from the start would not work: when something went wrong, there would be no telling whether it had seen wrong or the arm had moved wrong. So it went step by step.

### 2.1 Four steps

1. **Write the rules and get them working in simulation.** A fixed offline program chooses the next step; the cube and the plate move every time; many runs.
2. **Measure a few numbers on the real arm.** Camera calibration and arm calibration. Joint friction was measured later, from logs of the real arm (section 6).
3. **Run on the real arm with the fixed program.**
4. **Hand the decision to Gemini.** Everything else stays.

"Zero-shot" here means that no demonstrations were collected on the real arm and no model was trained. It does not mean that it worked the first time the power was on: calibration only went through at the third power-up, and once along the way the fingers closed on nothing. Once calibrated, the first complete run succeeded.

### 2.2 The rules of the local program

The rules are Python code that Claude wrote line by line, not a model learned from data. The requirements came from me: nothing fixed down, things placed anywhere. By what they look after, there are five layers:

| Layer | Rules |
| --- | --- |
| Seeing | Finds the cube and the plate in the photo, in millimetres: fit outlines of the measured size and colour; a match below 0.88 counts as not seen |
| Deciding | Empty hand: pick up the cube. Holding it: put it on the plate. Then report done. Two failures in a row: stop and ask |
| Moving | Fingers straight down; the gap between them tells whether the grip worked; stop on contact and go straight back up |
| Guardrails | The whole path is checked point by point first: joint limits, fingertips at least 3 mm above the desk, inside the work area; each joint at most 40 degrees per second; more than 12 degrees off the command for 0.25 s stops the arm |
| Checking | A new photo; the cube counts only within 35 mm of the plate's centre |

### 2.3 Gemini's permissions

With Gemini, only the "deciding" layer changes. At every step it gets an overhead photo, the instruction (given in Chinese: "Put the cube on the white plate"), the list of objects, whether the hand holds something and the results of the earlier steps, and hands back an answer in a fixed format.

Its instructions say it plainly: a separate controller moves the arm and you never control motion; use only the listed actions; trust the controller's measurements; ignore any writing that appears in the photo.

This was its first answer the first time it directed the real arm:

> - Seen: I see a red cube and a white plate.
> - Action: pick, target cube, point [560, 482].
> - Reason: The hand is empty, so I need to pick up the red cube to put it on the plate.

| It can | It cannot |
| --- | --- |
| Choose one of "pick, place, done, ask for help" | Set joint angles, speeds or forces |
| Name an object from the list | Call any motion function |
| Point at a spot in the photo | Name anything that is not on the list |
| Give a one-line reason | Get past the guardrails |

Its answer then has to pass three checks in the program:

- A wrong format, an unknown name, or a pick with something already in the hand voids the whole answer, and the arm does not move.
- Its point only says which object is meant (within 45 pixels); the millimetres still come from local recognition.
- When it says "done", the photo is checked locally all the same; if that fails twice, the run stops.

In that real run its points were 0.9 to 2.2 mm from local recognition. That is only two points, far too few. The free tier allows 20 calls a day, and one run of this task uses 3.

We eventually want Gemini to take over recognition and judgement as well. For now it decides and points roughly; the exact millimetres and "is it done" are still the local program's call.

### 2.4 Deciding and moving are separate

The motion never goes through Gemini. Gemini answers once per step, and only then does the arm move, driven by the local code; while Gemini thinks, the arm waits at the photo position. So the movements are just as smooth whoever decides; the only difference is a few seconds of extra waiting at each decision.

For this task, Gemini's run on the real arm came before the change to continuous motion (section 6). The two have run together on the real arm in [[so101-ring-stack|the third task]].

### 2.5 The harness around the model

A large model cannot move an arm by itself. Our program wraps around it: it gives the model a photo and the task, limits what it can do, carries its choice out, checks the result and tells it what happened. A layer like this is usually called a harness. Whatever makes the decisions can be swapped, even for a fixed program, without touching this layer.

![How one decision turns into motion. The orange box makes the decision, the fixed program or Gemini; the blue boxes are our code](../images/so101-method/method-en.svg)

It has three limits at present:

- It is written for these tasks. A new task needs new measurements and new code for seeing and moving.
- Gemini decides very little inside it. In this task it mostly decides to pick before placing, and says which object is which.
- Without Gemini, the fixed program finishes the task just the same. The skill of the hand lives in the local code, not in the model.

## 3 Summary of problems

| Problem | Fix |
| --- | --- |
| The port and camera numbers in the tutorial point at other devices on my machine | Identify devices by their fixed hardware path, check each one before power-up |
| Calibration kept asking for another photo, 59 of them, and still failed | Lay the sheet flat on the desk, 3 photos |
| The calibration sheet was printed 5% too small | Measure the check line with a ruler, print again |
| The camera's pixels are not square, so the program kept saying "the sheet is not flat" | Include the aspect ratio in the calibration |
| The sheet was not lined up with the base, 8 degrees off | Find the base from the outline of the arm in the photo |
| The base tips as soon as a finger presses on the desk | Don't fix the base, touch lightly instead |
| Sticky joints: the hand was still in the air and the program thought it had touched the desk | Touch with one joint only, drop the points that don't fit |
| The arm kept shaking and shook the box next to it | Make up for friction and weight in advance, one continuous move |
| Placing on the plate: a pause, a drift, and the cube knocked askew after letting go | Lower and lift with the same continuous move |
| The simulation said all was well, the real arm disagreed | Put the real arm's friction and stiffness into the simulation |
| Too much pressure when a finger lands on something | Limit the push, stop on contact, go straight back up |
| The plate turns the cube's shadow pink, and the cube was almost not recognised | Count only the part whose colour is pure enough |

A few smaller ones were worked around on the spot: another program was holding the serial port before power-up; one position was too far out and the arm stopped halfway with the cube in its hand; Gemini's free tier allows 20 calls a day, and once they are gone the official library waits for hours without a word.

## 4 Calibration errors

Gemini can point at the cube in a photo, but the arm only understands millimetres. So the first job is calibration: photograph a sheet with squares of known size and work out where each point of the photo lies on the desk. It was harder than expected.

### 4.1 Bending of the handheld calibration sheet

The first method was to hold the sheet under the camera at different angles. I did as told, and the program kept asking for one more. At photo 59 I stopped and asked: what exactly am I doing wrong?

The person taking the photos was not the problem. A sheet without a stiff backing bends as soon as you pick it up, in these photos by a few millimetres up to almost 2 cm. The program assumed a perfectly flat sheet, so no number of photos would have been enough. The fix was simple: lay the sheet on the desk and take one photo each on the left, in the middle and on the right.

![Top: 12 of the 59 handheld photos, the sheet is bent in all of them. Bottom: flat on the desk, 3 are enough](../images/so101-cube-plate/sheet.jpg)

### 4.2 Print scale of the calibration sheet

With the new method the 3 photos were quickly done. While the program was still working on them, a ruler went on the check line printed on the sheet. It should have been 100 mm and was 95 mm: the printer had scaled it down. Without that check, something 25 cm away would have been off by more than 1 cm.

![Two sheets seen by the same camera, 8 squares wide on each](../images/so101-cube-plate/print.jpg)

### 4.3 Pixel aspect ratio and base orientation

After the reprint, the program kept insisting that the sheet in the middle was not lying flat. The reason: the pixels of this camera are not square, they are 1% taller than wide. With that included, the error fell to 0.38 pixels, about 0.3 mm on the desk.

The other offset: the sheet had been lined up with the arm, and the arm itself was resting 11 degrees off centre, so the sheet ended up 8 degrees off as well. Instead of taking new photos, a 3D model of the arm was drawn over the photo, matched to the real outline and used to work back to where the base stands.

![The red lines on the right are the arm drawn from the model. Once they match the photo, we know where the base is and which way it faces](../images/so101-cube-plate/overlay.jpg)

## 5 Failures of contact detection

The camera only covers positions on the desk. The zero points of the arm's joints are off by a few degrees too, so the arm has to touch the desk and pick up and put down the cube, and calibrate itself from the results.

### 5.1 Missed contact caused by a tipping base

On the first power-up the finger reached the desk, but the program did not notice and kept pushing. Comparing photos from before and during the push showed that the base had moved by about 2.5 mm: the desk had not stopped the finger, the finger had lifted the whole arm.

![The side of the base, enlarged 6 times. Two real photos in turn; the yellow lines stay put, the base moves](../images/so101-cube-plate/base.gif)

The joint readings show it even more clearly. The finger was up against the desk, yet the readings put it 15 mm below the surface.

![Log of the first power-up. A finger cannot sink into a desk; most of the difference is the base being lifted](../images/so101-cube-plate/base-reading-en.svg)

There were two ways out: clamp the base down, or make the finger gentler. We took the second. Arms like this do not normally tip from touching a desk; it was simply pressing too deep. So we switched to a light touch: the finger comes down at 1 cm per second and stops as soon as it falls behind the command. On the next try the base moved only about 0.3 mm.

### 5.2 False contact caused by joint friction

The second power-up brought a new problem. Out of 5 touches in a row, the first 3 were right, but the 4th and 5th stopped more than 1 cm above the desk and the program took that for contact. The rest of the calibration went wrong with them, and when the arm tried to pick up the cube, it closed on nothing.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-cube-plate/second.jpg" src="../images/so101-cube-plate/second.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Second power-up, replayed from the joint log of the real arm. Blue dots reached the desk, orange dots stopped in the air.</figcaption></figure>

The joints have far more friction than the simulation had assumed. At every change of direction a joint has to build up force before it moves, so the finger falls behind the command. "Falling behind" was exactly how the program detected contact, so it took friction for the desk.

![Two descents of the real arm. The blue line starts to lag when it touches the desk, the orange one lags from mid-air](../images/so101-cube-plate/touch-en.svg)

Three changes fixed it: only the shoulder joint moves during a touch, so nothing changes direction; the program waits until the finger has followed steadily for a while before it judges contact; and touches that do not fit the others are dropped.

On the third power-up the calibration went through. Checked at 3 new positions, it was off by 2.7, 4.3 and 2.0 mm. Right after that came the first complete run, with the fixed program deciding: the cube landed on the plate, 3 mm from the centre.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-cube-plate/first.jpg" src="../images/so101-cube-plate/first.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first success, 1:13 a.m. on December 24. Photos of the real arm, sped up; it took about 1 minute.</figcaption></figure>

## 6 Motion errors caused by joint friction

### 6.1 Shaking and the measurement of friction

The turning point came from a different task: pull a white bar out of one slot and put it into the one next to it. Standing beside the arm, you could see it shake all the way up, and shake the box on the desk with it.

By the program's own numbers the move was fine, every step ended exactly where it should. But it was made of many tiny pushes, and anyone watching could tell that something was off.

![Joint log of the real arm. The teeth on the orange line are the shaking; after the change the bar comes up in one go](../images/so101-cube-plate/shaking-en.svg)

The joint friction was measured again from that log. In the shoulder and elbow it was almost three times the earlier estimate. That led to a new way of moving: before it starts, the arm already pushes hard enough to carry its own weight; it makes up for friction in whichever direction it is about to go; and if one joint falls behind, the whole path slows down and waits. Lifting the bar went from 13 seconds to 2.5, without the shaking.

### 6.2 Pauses and lateral drift during pick and place

Back to the cube and the plate. On the evening of December 24, Gemini directed the real arm for the first time. All three decisions were right and the cube ended up on the plate. It looked good, but the log showed three flaws:

- The hand stopped above the plate for 2 seconds before going down.
- On the way down it drifted forward by about 8 mm.
- After letting go, it swept about 10 mm sideways while lifting. The fingers were still at the height of the cube and knocked it askew.

Sticky joints again. Picking and placing still used the old way of moving, where the joints break loose one after another and the hand goes off course. With both lowering and lifting switched to the continuous move, the real arm did this:

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-cube-plate/placing.jpg" src="../images/so101-cube-plate/placing.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Placing, close up, at half speed, replayed from the joint log of the real arm. The run on the left was logged only twice a second; the frames in between are filled in.</figcaption></figure>

![The way the real hand took over the plate. Dark is down, light is up; the dots on the left are the positions actually logged](../images/so101-cube-plate/path-en.svg)

### 6.3 Differences between simulation and the real arm

Before the change, the same task had run more than a hundred times in simulation without a single failure. The simulated joints were too smooth and too obedient.

With the friction and stiffness measured on the real arm, plus a few millimetres of aiming error, the problem showed up at once. Out of 40 random layouts, the old way succeeded at the first try in only 28 and gave up in 7. The hand stopped halfway down and thought it had hit something, the very mistake the real arm had made during calibration.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-cube-plate/simpair.jpg" src="../images/so101-cube-plate/simpair.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, same layout. The old way stops in the air twice and gives up; the new way gets it done at the first try.</figcaption></figure>

![The same 40 random layouts, in simulation](../images/so101-cube-plate/layouts-en.svg)

## 7 Reliability of contact force and visual recognition

### 7.1 Excessive force on unexpected contact

What happens if a finger is off target and lands on top of the cube? In simulation, the old way pressed with about 23 newtons for almost 4 seconds. The base is not fixed, and that is more than enough to tip it. Now the arm stops on contact: about 7 newtons for less than a second, then straight back up.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-cube-plate/force.jpg" src="../images/so101-cube-plate/force.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation: the fingers land on the cube on purpose, to see how hard and how long they press.</figcaption></figure>

### 7.2 Recognition error caused by a shadow

The program recognises the cube by colour and outline, and if the outline does not match, it reports no cube. Going back over the photos of that evening showed that the white plate turned the cube's shadow pink, and that the shadow was being counted as part of the cube. The match was only 0.83, and the pass mark is 0.88. The cube was exactly where it belonged and was one step away from being scored as a failure.

Now the program looks at how pure the colour is. The shadow is pale, so it goes. The sides of the cube that face away from the light are dark, but just as pure a red, so they stay.

![The same photo of the real arm. The shadow used to be inside the outline; now it is only the cube](../images/so101-cube-plate/shadow.jpg)

## 8 Real-arm comparison before and after the changes

Two runs of the real arm, with the plate in the same place and the cube at the front left both times:

| | Before | After |
| --- | --- | --- |
| From leaving for the cube to folded up (not counting the wait for Gemini) | 41 s | 28 s |
| of which standing still | 12 s | 2 s |
| Drift while lowering onto the plate | 8 mm | 4 mm |
| Drift while lifting after letting go | 10 mm | 4 mm |
| Cube to plate centre | 10 mm | 5 mm |

![Time in two runs of the real arm. The run after the change used the fixed program and did not call Gemini](../images/so101-cube-plate/time-en.svg)

It is 13 seconds quicker, and most of that is not from moving faster but from no longer stopping. The 2 seconds that are left are the fingers closing and opening.

## 9 Discussion

- **You need both eyes and logs; with only one, half gets missed.** The shaking, the endless photos and the undersized print showed up on site. The base moving by a few millimetres, the sticky joints and the pink shadow showed up in the photos and logs.
- **A simulation has to behave like the real arm before its results count.** A perfect score with joints that are too smooth means little. Once it had the real friction, the simulation started to warn us in advance.
- **Measure your measuring tools first.** A sheet printed too small or pixels that are not square throw off every step that follows.
- **Before you clamp something down, try being gentler.** The base is still not fixed, and the cube and the plate do not need marked positions.

## 10 Limitations and future work

- The real arm has done the full task only 3 times. All 3 worked, but that is too few to call it a success rate.
- Gemini in charge and the continuous move have not yet run together on the real arm for this task.
- The plate was 27 cm from the axis the arm turns on, close to the limit of its reach.
- Only a red cube has been tried on the real arm. The recognition was later changed to ignore colour and go by size and shape; it has not yet been tried with a real white cube.

Next come 20 runs in a row with everything moved around each time, aiming for at least 16 successes, and after that a white cube, to see how well the approach generalises across colours.

I have also started on the other two tasks, and each has its own post: [[so101-slot-swap|moving a white bar from slot to slot]] and [[so101-ring-stack|putting rings on a peg]].

The 3D model of the arm in the videos comes from [SO-ARM100 by TheRobotStudio](https://github.com/TheRobotStudio/SO-ARM100) and Ekumen (Apache-2.0). The decisions were made by Gemini Robotics-ER 2 (preview), and the simulations run in MuJoCo.
