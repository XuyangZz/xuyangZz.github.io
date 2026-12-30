---
title: SO-101 Autonomous Cat Drawing: Zero-Prior Joint Loop from Simulation to Real-Arm Blind Test
subtitle: No calibration and no rules, just five joint angles and two cameras, and the instruction to draw a cat. In simulation it drew a whole cat. On the real arm it left a wobbly cat face.
summary: All hand-written rules removed, the model drives the joints by looking at photos and draws a cat.
date: 2026-12-29
---
# SO-101 Autonomous Cat Drawing: Zero-Prior Joint Loop from Simulation to Real-Arm Blind Test

In the first three tasks ([[so101-cube-plate|the cube on the plate]], [[so101-slot-swap|the bar between slots]] and [[so101-ring-stack|the rings on a peg]]), programs written in advance did the seeing, the geometry and the joints, and the model at most looked at photos and decided. This time I wanted to ask the opposite: take all of that away. Can a model look at photos, nudge joints one at a time and draw a cat?

So it gets nothing: no inverse kinematics, no camera calibration, no word on where the pen or the paper are. It can read five joint angles and the gripper angle, take photos with the overhead and wrist cameras, and send joint targets. The prompt is one sentence: `Draw a cat on the paper using the robot arm.`

It ran in simulation first, then on the real arm through exactly the same interface. Through the interface, the two look exactly alike.

## What it can do

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-draw/d-real-timelapse.jpg" src="../images/so101-draw/d-real-timelapse.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The whole blind run on the real arm, overhead camera, 40x speed: picking up a marker lying flat, picking it up again after drops, and stopping on its own, 18 min 54 s in all.</figcaption></figure>

### In simulation: a whole cat

A sheet of white paper on the desk, a black pen standing in a holder next to it. The model was Antigravity (`gemini-4-neon-high`), and it used about 22 minutes and 832 calls.

It first nudged joints and compared photos to learn which joint moves the hand where. Then it pulled the pen out of the holder and drew ears, eyes, nose and mouth, whiskers, a collar with a bell, a body, front paws and a curled tail. Finally it put the pen back in the holder.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-draw/d-sim-cat.jpg" src="../images/so101-draw/d-sim-cat.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation, put together from the 57 overhead observations and the final picture.</figcaption></figure>

![The final picture in simulation: a complete cat in the middle of the paper, the black pen back in its holder](../images/so101-draw/d-sim-final.jpg)

### On the real arm: a cat face

On the real desk there was no holder, just a smooth black whiteboard marker lying flat to the right of the paper. The model this time was Codex (`gpt-6.3-astra`).

<ul class="timeline">
<li><time>0–140 s</time><span>Hits the desk guard 6 times in a row, adjusts the wrist, picks up the flat marker and lays down the first ink.</span></li>
<li><time>140–410 s</time><span>The marker slips between the fingers, the eyes barely show, and it falls off to the left of the paper.</span></li>
<li><time>410–580 s</time><span>Sees the fallen marker in the photo and picks it up again. After another slip it grips it the other way round, and the lines come out darker and more continuous.</span></li>
<li><time>497 s</time><span>The wrist camera drops off; it carries on looking from above only.</span></li>
<li><time>1104 s</time><span>The marker is still slipping, so it puts it down, lifts the arm and stops.</span></li>
</ul>

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-draw/d-real-pickup.jpg" src="../images/so101-draw/d-real-pickup.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>The first grab of the flat marker and the first attempt at ink, 6x speed. Left: the overhead camera. Right: the wrist camera.</figcaption></figure>

![The final picture on the real arm: a rough cat face with stray lines from slips, the marker put down on the left, the arm folded at rest](../images/so101-draw/d-real-final.jpg)

## Where it went wrong

### The marker slipped in the hand

In simulation the pen stands in a holder, never slips in the jaws and feels no sideways force. On the real arm it is a smooth barrel in hard plastic jaws, and the servo drops its force after about 1.7 seconds of squeezing. As soon as the tip drags on the paper, the marker turns between the fingers; once it turns, the line breaks or the marker falls.

### The guard and the marker fought over a millimetre

To never hit the desk, the real arm keeps the fingertips at least 3 mm above it. The guard fired 8 times. It saved the desk, and it also shrank the room for picking up a marker lying flat to a few millimetres.

### The camera cable was pulled out

Long runs of large movements kept bending the wrist camera cable, and at 497 seconds the USB camera dropped off. With two cameras, it simply went on with the overhead one.

### Real time is expensive

The real arm is limited to 28 degrees per second, and every move and photo takes real time. In 19 minutes there were 205 interactions; in simulation, 832 in 22 minutes.

## What I make of it

**The loop closes without any rules.** Working out hand and eye, picking up the pen, drawing, recovering a dropped pen, switching to one camera: the model did all of that on its own.

**Most of the real-arm obstacles are physical.** A pen it cannot hold, a guard that eats the margin, a cable that comes loose: no change to the prompt fixes those.

**The two runs cannot be compared directly yet.** Simulation and the real arm used two different models, and the real arm ran only once. How much of the gap is the model and how much the hardware cannot be told apart.

**If a model drives the joints, the guards have to stand outside it.** In this run they stepped in 18 times, with no accident.

## What's next

- **First let it hold the pen.** Silicone grips on the jaws and a simple holder or a sleeve with some give, so the servo does not squeeze until it lets go.
- **Secure the camera cable.** No tugging on USB when the wrist turns.
- **Compare under the same conditions.** Then let both models draw a few times each on the same desk.

## References and credits

- The simulation runs in [MuJoCo](https://mujoco.org). The 3D model of the arm is from [TheRobotStudio's SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) and Ekumen (Apache-2.0).
- The models were Antigravity's `gemini-4-neon-high` and Codex's `gpt-6.3-astra`.

<details class="more">
<summary>Details: the interface, the isolation, the guards and the data</summary>

#### Two rules

Strict isolation of information, and one client protocol for both simulation and hardware.

#### The six calls given to the model

The model starts in a fresh empty directory inside an OS sandbox with no network: it cannot read the project code, past logs or the internet (reading the project directory fails with `Operation not permitted`). The directory holds only `robot.py` and a generic interface note:

| Call | Role | Returns / constraints |
| --- | --- | --- |
| `get_state()` | Read the current state | Only its own body: 5 joint angles (deg), gripper angle, joint limits, elapsed time; no calibration, table height or pen position |
| `observe("top" \| "wrist")` | Take a photo from above or from the wrist | A local `640 × 480` PNG |
| `move_joints(q, duration)` | Go to a set of joint angles | 5 targets (deg) and a duration (s) |
| `move_path(points, dt)` | Follow a joint-space path | A list of joint vectors and the time per segment |
| `set_gripper(angle)` | Open or close | Larger opens, smaller closes |
| `stop()` | Stop and finish | Holds the current position and exits |

#### The host side

`host.py` on the host talks to the sandboxed process through request and reply files: it reads and writes with `dir_fd` and `O_NOFOLLOW` so a symlink cannot escape, caps each request at 500 KB, cleans the single-line JSON, times out each call after 110 seconds and the whole session after 60 minutes. The model never sees the back end and cannot tell the simulator (`server.py`) from the real arm (`real_server.py`).

#### The five guards on the real arm

Because the model sends raw joint targets, the real server sits on top of the daemon that owns the serial bus and both cameras, and adds five guards:

- **Speed**: requests above 90 degrees per second are refused; the arm never goes faster than 28.
- **Joint limits**: wrist roll is held within ±100 degrees so the wrist camera cable cannot be twisted off.
- **Workspace**: every path is refined to 2-degree steps and checked point by point for fingertips at least 3 mm above the desk and inside the work area; otherwise it does not move.
- **Contact**: a tracking error above 5 degrees stops the arm.
- **Recording and shutdown**: both cameras record at 30 frames per second; at the end an unobstructed final photo is taken, and the arm folds back only once the fingers are empty.

#### The two runs in numbers

| | Simulation | Real arm |
| --- | --- | --- |
| Model | Antigravity `gemini-4-neon-high` | Codex `gpt-6.3-astra` (default reasoning effort) |
| Pen at the start | Upright in a holder | Deli 6817 whiteboard marker flat to the right of the paper, no holder |
| Time | 1324.65 s (22 min 5 s) | 1134.05 s (18 min 54 s) |
| Calls | 832 (53 refused) | 205 (18 blocked) |
| Outcome | A complete sitting cat (1810 ink segments), pen put back | A rough cat face with slip lines, marker put down on the left |

The 832 simulation calls: 371 state reads, 315 single moves, 83 photos, 34 gripper, 28 paths, 1 stop. The first ink came at call 598 (895.5 s).

The 205 real calls: 76 photos, 48 paths, 44 single moves, 25 state reads, 11 gripper, 1 stop. Of the 18 blocks, 8 were fingertips below 3 mm above the desk, 6 were outside the work area and 4 were wrist camera errors.

</details>
