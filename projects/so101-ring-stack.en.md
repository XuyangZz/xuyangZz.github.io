---
title: Hands for Gemini (3): Thread and Set Upright — the Tower of Hanoi
subtitle: A peg that is not fixed, two rings, half a millimetre of play on each side, and an arm that is off by two or three. The first time on the real arm, both rings went on. Only the recording showed that the tall one was luck.
summary: Putting two rings on a peg that is not fixed, and standing things up again when they fall.
date: 2026-12-26
---
# Hands for Gemini (3): Thread and Set Upright — the Tower of Hanoi

The third task is the opening move of the Tower of Hanoi: a peg, a flat ring and a tall ring on a desk, and the arm has to put the big one on first, then the small one.

Three things make it hard. There is little play: the hole is 10 mm, the post 9, which leaves 0.5 on each side, while the arm is off by 2 to 3 mm. Nothing is fixed: the peg and its base together weigh perhaps a dozen grams, so a touch tilts them and a push sends them off. And the last step is out of sight: once the ring is over the post, the hand hides it from the camera above.

![Section through the three parts, in millimetres, measured by me. The hole is 10, the post 9, which leaves 0.5 on each side](../images/so101-ring-stack/parts-en.svg)

![The real parts for the slot swap and the ring stacking. Top: the box with two slots and the white bar. Bottom: the post and rings from the stacking task](../images/so101-slot-swap/parts-photo.jpg)

The roles are the same as in [[so101-cube-plate|the first task]]: Gemini looks at photos and decides the next step, a local program does the moving, Claude writes the code, runs the simulations and reads the data, and I set things out, measure them and stand by the power plug. Again there are no demonstrations.

## What it can do

<ul class="timeline">
<li><time>Dec 24, 20:00</time><span>Work on the code begins.</span></li>
<li><time>Dec 25, 08:16</time><span>First run on the real arm. Both rings go on.</span></li>
<li><time>Dec 26, early</time><span>With the motion changed, two more successful runs, the second directed by Gemini.</span></li>
<li><time>Dec 26, afternoon</time><span>It stacks, takes off, lays things out somewhere else and stacks again: 36 cycles, 31 complete.</span></li>
<li><time>Dec 27, morning</time><span>Parts fall over, and it stands them up itself.</span></li>
<li><time>Dec 28, 06:03</time><span>Another night of running, 29 cycles. With the last version, 11 out of 12.</span></li>
</ul>

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/cycles31.jpg" src="../images/so101-ring-stack/cycles31.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The 31 complete cycles of December 26 at 40 times the speed, seen from above. The number at the top left is the cycle.</figcaption></figure>

The way it handles surprises says more than the count. A flat ring that ends up standing on its edge like a coin gets pushed over. A fallen stack gets stood up in one go by the tall ring. Once, someone took a ring away halfway and put it down somewhere else; the arm went after it and carried on.

### If you can't aim, don't

The most direct way is to hold the ring right above the post and let go. Out of 40 tries in simulation, it went on 8 times. Nothing worked beyond an error of 1.3 mm, and the median error was 1.9 mm.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/straight.jpg" src="../images/so101-ring-stack/straight.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation. The hole is off by 1.9 mm; the ring lands on top of the post and slides off.</figcaption></figure>

The answer is to tilt the ring by 38 degrees, bring its low side 3 mm below the top of the post, and pull it outward from the inner side of the post while swaying left and right. The low edge of the hole works like half a cup: the post can be off by a few millimetres and still gets scooped in. Then the ring is levelled.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/scoop.jpg" src="../images/so101-ring-stack/scoop.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The same motion with the flat ring: simulation on the left, the wrist camera of the real arm on the right. When the post comes up through the hole, it has been caught.</figcaption></figure>

By the time the ring is level, the post has usually been pulled askew and the ring will not go down. Pulling back just 4 mm lets the post stand up by itself, and the ring slides down. In the same 56 cases, first-try successes went from 30 to 55.

### If the scoop misses, feel around on the spot

A miss does not mean starting over. The ring stays above the post, the wrist camera sees how far off it is, and the arm shifts a little and tries again; it remembers where it worked and goes there first next time. If the ring is resting on top of the post, it moves by the offset it sees and then tries a millimetre at a time. In simulation, with a fixed error added to the arm, rings put on went from 57 of 72 to 71, and by the sixth ring it nearly always got it at the first go.

### The run Gemini directed

On the morning of December 26 the deciding went to Gemini, with the same motion. Before this run one more check was added: a photo before and after lowering, looking at the front feet of the arm's base. If they have moved, the ring is resting on top of the post and the fingers must not open.

Gemini was called 3 times and was right every time:

| Call | What it saw | Decision | Reason |
| --- | --- | --- | --- |
| 1 | The peg is empty, both rings on the table | Stack the flat ring | The task wants the large ring at the bottom, so the flat ring goes first |
| 2 | The flat ring on the peg, the tall ring on the table | Stack the tall ring | The flat ring is on; now the tall one goes on top |
| 3 | Flat ring below, tall ring above | Done | Both rings are on the peg in the correct order |

Both rings ended up on the peg, 102 seconds in all. The flat ring did not go on at the first try: closing on nothing after letting go showed that it had not dropped, so the arm put it back on the desk and picked it up again, about 25 seconds more. Each decision costs about 5 seconds of waiting; the movements come from the same program and look just as smooth.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/gemini-run.jpg" src="../images/so101-ring-stack/gemini-run.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The run directed by Gemini, at real speed. The pause of a few seconds in the middle is Gemini looking at the photo to decide the next step. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

### When things fall, stand them up

Two fingers holding a part can only turn it the way the hand turns, so it takes two steps. First, with the fingers pointing straight down, pinch the lying part and turn the wrist so that it lies along the direction of the arm. Then pinch it again with the hand tilted and move along the arm while tilting the other way, so that the part turns by about 60 degrees with its base pointing down. When it touches the desk, let go. Its own weight does the rest: a tall ring leaning less than 36 degrees, or a peg leaning less than 53, stands back up.

A flat ring standing on its edge gets pushed over, one that rolled far away is pinched with the hand leaning forward and brought back, and if parts stand too close for the fingers, one is moved first. Only when the same thing fails twice in a row does the arm stop and wait.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/tidy.jpg" src="../images/so101-ring-stack/tidy.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first automatic tidy-up on the real arm, at 3 times the speed: the tall ring first, then the peg, 154 seconds in all. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

A whole stack falling over is another matter. The first version tried to pull the rings off one by one; on the real arm it gripped and put down again and again for about 6 minutes, until it was stopped.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/stack-fail.jpg" src="../images/so101-ring-stack/stack-fail.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first way of handling a fallen stack, at 10 times the speed: grip the tall ring and pull, fail, put it down and try again.</figcaption></figure>

So now it grips the tall ring and stands up the whole stack. The stack's centre of gravity is low, so from about 20 degrees off upright it stands by itself. The first two tries still failed: the hand moved only 2 or 3 cm inward and stopped, because the wrist camera ran into the arm's own base. Turning the wrist 180 degrees, so that the camera faces outward, lets the hand come about 4 cm further in; and now the fingers stay closed unless every part of the motion has finished. After that the stack stood up at the first try, with both rings still on the peg.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/stack-up.jpg" src="../images/so101-ring-stack/stack-up.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>After the change: a fallen stack stood up at the first try, at real speed. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

## Where it went wrong

### The first success had luck in it

On the morning of December 25 both rings went on at the first try, in 63 seconds, and the photo check passed.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/hero.jpg" src="../images/so101-ring-stack/hero.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first time the real arm put both rings on, at real speed, about 1 minute. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

But after the tall ring, the peg stood almost 3 cm from where it had been.

![Before, after the flat ring, after the tall ring. The yellow circle is where the peg stood at the start](../images/so101-ring-stack/photos.jpg)

Frame by frame, the video showed a piece of the post still sticking out below the tall ring just before letting go, the ring sliding about 1 cm up between the fingers, and the whole arm leaning back, then springing forward as the fingers opened.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/tip.jpg" src="../images/so101-ring-stack/tip.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The real arm at real speed. On the left the yellow lines stay put: the arm leans back, then springs forward when it lets go. On the right the tall ring slides up between the fingers and only drops once they open.</figcaption></figure>

The ring had caught on top of the post, and the program kept pushing. The base only stands on the desk. With the hand stretched out, pushing down with two or three newtons is enough to tip it up at the front. The joints keep turning all the same, so the program believed the hand had gone down 24 mm; in fact it had gone down 8. The ring dropped by itself once the fingers opened, and the jolt knocked the peg away.

![Log of the real arm. The blue line is measured from the video: the closer the camera, the larger the base of the peg looks. After letting go, the two lines agree again](../images/so101-ring-stack/height-en.svg)

None of the hundred or so simulated runs had ever complained, because the simulated base was bolted down. Once it just stood on the desk, only 76 of 100 rings went on at the first try, and the base tipped by up to 11.5 degrees.

The fix is not to push. People do not press down to put a ring on a peg either: once the hole is over the post, the fingers open a little and the ring falls to the bottom by itself; then the hand rises and closes on nothing, and only if there is nothing there does the ring count as down. And how to know it is not resting on top? The arm compares itself with itself: before scooping it lowers 8 mm through free air and notes the effort; anything more later means it is resting on something.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/pair.jpg" src="../images/so101-ring-stack/pair.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, same layout, photo positions 3 mm too far out in both. Top: the old motion. Bottom: the new one. The number at the top left is how far the base has tipped.</figcaption></figure>

### The right height, with the ring beside the post

The program used to judge success by height. In a set of simulations made harder on purpose, the scoop got stuck halfway with the ring still on the inner side of the post, and the program pushed down as usual. The ring landed beside the post, on top of the flat ring, and the top of the flat ring is exactly where the tall ring belongs. The height matched, so it let go.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/fake.jpg" src="../images/so101-ring-stack/fake.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>A false success in simulation. The ring is beside the post but at just the right height, and falls over as soon as it is released.</figcaption></figure>

Now every part of the motion has to be confirmed as finished; if not, the hand lifts and starts over. On the same hard cases, successes went from 4 out of 13 to 12, and false successes from 2 to 0.

### It could not see, and could not line up

The first step on the real arm was just a photo. The peg and the flat ring were recognised, the tall ring was not: the mat beside it reflected light and looked grey, nearly as white as the ring. One more rule, "much brighter than its surroundings", fixed it.

![Left: the real photo. Middle: the old rule, with a large part of the tall ring missing. Right: with brightness added](../images/so101-ring-stack/glare.jpg)

Then came picking up the flat ring and putting it back. Each time it ended up 3 mm further out than before: positions from the photo were further out than where the hand really went.

![Picked up and put back: two real photos in turn, the yellow line stays put](../images/so101-ring-stack/offset.gif)

The base is not fixed, so one bump and the calibration is out of date. So the arm measures it by itself: it puts the flat ring down in empty spots, takes a photo each time, and compares where the hand thought it was with where the photo shows it. Running many cycles later showed that sideways, the photo and the arm also differ in scale by about 1.6%, about 4 mm with the parts on opposite sides, while the scoop only tolerates 2 to 3. Now it uses 9 spots and measures shift, rotation and sideways scale together, in about 3 minutes.

### Problems that only many runs bring out

The 36 cycles of December 26 had 5 failures, all ordinary: one corrupted packet on the serial line stopped the whole program; the flat ring ended up standing on its edge; the peg was gripped too high while taking the rings off and dragged over; during a drag the hand pressed on the mat and the peg did not arrive; and the flat ring was let go without being on the post. Each became a change in the code that evening.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/fails.jpg" src="../images/so101-ring-stack/fails.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Three of them at twice the speed: 1, the flat ring is let go without being on the post and rolls aside; 2, the flat ring ends up on its edge; 3, the peg is dragged over while the rings are taken off. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

### A dangerous push

On the morning of December 27 the flat ring jammed on the post. The arm lifted the whole peg with it, thought it was holding just a ring, and pressed down for 4 seconds, until it was stopped.

That day every downward move got a force limit. The first version barely worked in simulation: it waited until the hand lagged 3 mm, but the base tipped first and the joints carried on. Now, as soon as several joints fall a little behind together, the arm backs off 10 mm and comes down again; only the same height twice counts as real contact. In simulation it stopped 246 of 247 hits.

The night of running turned up a few more things. The gripper drops to a quarter of its force 1.7 seconds after closing. After the wrist camera dropped out, the program kept judging from an old picture and said ten times in a row that the post was not in the ring. And the rule for whether the flat ring sat crooked kept raising false alarms; a small classifier of 34 KB replaced it, the only learned part in the whole system.

## What I make of it

**Watch the recording even when it worked.** The rings were on and the photo check passed. Judged by the result alone, the first run was a success. The flaws were all in how it got there.

**What the simulation lacks, it cannot warn about.** In the first task it lacked joint friction, this time a base that can tip.

**Joint readings assume that the base stays put.** When it does not, they raise no error; they just give a wrong number. Something else has to check them.

**If force is not needed, don't use it.** Gravity is quite enough to take a ring to the bottom.

**Never failing is hard; cleaning up after a failure is more realistic.**

## What's next

- **Knock things over while it keeps going.** After the changes, all 80 cycles of this passed in simulation; on the real arm it has not been tested yet.
- **Let Gemini direct repeated runs and tidying up.** For now the local program decides.
- **Three pegs.** There is only one so far; the real Tower of Hanoi needs three, with rings moving between them.

## References and credits

- Liang et al., [Code as Policies: Language Model Programs for Embodied Control](https://arxiv.org/abs/2209.07753), ICRA 2023.
- The 3D model of the arm in the videos is from [TheRobotStudio's SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) and Ekumen (Apache-2.0). The decisions were made by Gemini Robotics-ER 2 (preview), and the simulations run in MuJoCo.

<details class="more">
<summary>Details: the local program's rules, Gemini's permissions, the problem list and the data</summary>

#### The rules of the local program

The rules are programs Claude wrote. The only learned part of the whole system is the check for a flat ring sitting crooked.

| Layer | Rules |
| --- | --- |
| Seeing | Fit outlines of the measured sizes; the parts are all white, so on a green mat they are found as "not green enough" and "brighter than the surroundings"; parts lying down or standing on edge are fitted too; a small classifier on the wrist picture tells whether the flat ring sits crooked |
| Deciding | Fixed program: flat ring first, then tall; a photo check after each; if something has fallen, rolled away or stands too close, tidy up first |
| Moving | Tilt the ring 38 degrees, bring the low edge about 3 mm below the top of the post, pull outward from the inner side while swaying; level it and lower it almost without force; after a miss, look and try again on the spot |
| Letting go | The ring is at least 4.5 mm down the post (if nothing is touched on the way, it goes on to 6.5 mm), the wrist camera sees the top of the post inside the hole, and the front feet of the base have not moved in the overhead photo; then close on nothing to confirm it dropped |
| Verifying | A new photo: the ring is on the peg, in the right order |
| Tidying up | Pinch a fallen part, tip it up and let go so that it stands up on its own |
| Guardrails | Same as in the first task; every downward move is limited in force; stop and ask after two failures in a row |

Repeated runs have one more set of guards: if a servo reaches 52 °C, the arm folds up and rests until it has cooled to 44 °C; if 3 cycles in a row fail to get the rings on, a ring will not come off or a photo cannot be read, it parks and waits for a person.

#### Gemini's permissions

With Gemini, only the "deciding" layer changes. It gets a photo of the part of the desk the arm can reach (cut out and enlarged), the instruction "put both rings on the peg, the big one at the bottom, the small one on top" (given in Chinese), a description of what the peg and rings look like from above, and the results of the earlier steps.

It hands back what it sees, which rings are already on the peg, the next step (stack a ring, done, ask for help), a point for the ring and one for the peg, and a reason. What it says is on the peg has to agree with local recognition, and both points have to be within 28 pixels (about 22 mm) of where local recognition found the parts. Otherwise the arm does not move. The motion is not its business either.

The four points it gave were 0.7 to 3.7 mm from local recognition. Repeated runs and tidying up are decided by the local program alone: 30 cycles would have needed 90 calls, more than the free limit of 20 a day. The program around the model is its harness (why that word applies is in the [[so101-cube-plate|first post]]).

#### Problems met along the way

| Problem | Fix |
| --- | --- |
| Held right above the post and released, the ring went on 8 times out of 40 | Tilt the ring and scoop the post up with the low edge of the hole |
| The post gets pulled askew and the ring will not go down | Pull back 4 mm and let the post stand up |
| The ring ends up beside the post, and the program says it is on | Never push down unless the previous move has finished |
| In real photos part of the tall ring is missing, so it is not recognised | Go by brightness where the mat reflects light |
| Positions from the photo are 3 mm further out than the hand | Let the arm measure this itself and correct it |
| Pushing down tips the base, and the program thinks the ring has arrived | Stop pushing, let the ring drop |
| The base was bolted down in simulation, so nothing ever went wrong there | Let the simulated base just stand on the desk too |
| Taking the rings off dragged the peg over | Grip the base instead |
| Photo and arm disagree on the left-right scale | Measure the scale in the self-calibration too |
| A fallen part meant stopping to wait for a person | Let the arm stand it up |
| A fallen stack would not stand up | Turn the wrist 180 degrees so that the camera faces outward |
| The flat ring jammed, and the arm lifted the peg and kept pushing down | Limit the force of every downward move |
| The gripper drops to a quarter of its force 1.7 s after closing | Every so often open a tiny bit and close again |
| The wrist camera dropped out and the program judged from an old picture | Check that the picture is new first |
| Friction keeps the joints lagging, so free air counts as contact | Count only lag that keeps growing |

Two rules held throughout: none of the parts may be fixed, and every move of the real arm is recorded by both cameras. The recordings were meant for these posts and turned out to be the main way of finding out what was wrong.

#### Simulation: old and new motion

The same 50 layouts, including a wrist 1 degree off, photo positions 3 mm too far out, and joints that are stickier or smoother than usual:

![100 rings in simulation. With the old motion 2 did not go on; with the new one 3 needed a retry](../images/so101-ring-stack/outcomes-en.svg)

| | Old motion | New motion |
| --- | --- | --- |
| Both rings on | 49 sets | 50 sets |
| On at the first try | 76 rings | 97 rings |
| Base tipped by more than 1 degree | 7 sets | 2 sets |
| Largest tilt of the base | 11.5 degrees (limit of the simulation) | 2.0 degrees |

#### Self-calibration

![Simulation, with photo positions set 3 mm too far out and 2 mm to the right on purpose. Blue dots: where the hand thought it put the ring. Arrows point to where the photo shows it, 10 times enlarged. Grey circles: the peg and the tall ring](../images/so101-ring-stack/aim-en.svg)

Closing the fingers only centres the ring along the direction they close in, so every other time the wrist is turned by 60 degrees, which covers both directions.

#### The second real run and one full cycle

At 5:50 a.m. on December 26 the arm first calibrated itself: the photo positions turned out to be 1.9 mm too far forward and 1.8 mm too far left. Then came a full run with the new motion, 74 seconds. The flat ring went on at the first try. The first time, the tall ring stopped about 6 mm below the top of the post; it was already on, but the program took it to be resting on top, searched around and got it on at the second try. The base never tipped.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/second-run.jpg" src="../images/so101-ring-stack/second-run.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The second real run, with the new motion, at real speed. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

In the repeated runs, putting both rings on took about 50 seconds, taking them off about 45. After recalibrating, the flat ring went on at the first try 27 times out of 28, the tall ring 21 times out of 27. In all 63 releases on the real arm on December 26 where the ring really was on, the wrist camera saw the top of the post within 6.1 mm of the centre of the hole; in the one where it was let go without being on, 7.6 mm. Now the arm does not let go above 9 mm (6.8 mm if the ring is not all the way down yet).

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/cycle.jpg" src="../images/so101-ring-stack/cycle.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>One complete cycle at real speed: both rings on, then off again and laid out. Left: the camera above the desk. Right: the camera on the wrist.</figcaption></figure>

</details>
