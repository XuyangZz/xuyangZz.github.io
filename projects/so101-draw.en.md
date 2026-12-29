---
title: SO-101 Autonomous Cat Drawing: Zero-Prior Joint Loop from Simulation to Real-Arm Blind Test
date: 2026-12-29
---
# SO-101 Autonomous Cat Drawing: Zero-Prior Joint Loop from Simulation to Real-Arm Blind Test

In the first three tasks ([[so101-cube-plate|cube into plate]], [[so101-slot-swap|bar between slots]], and [[so101-ring-stack|Tower of Hanoi]]), the model only looked at photos and made high-level decisions, while hand-written local Python rules handled perception, geometry, and motion.

This time we removed all hand-written rules: no inverse kinematics (IK), no camera calibration, no pen coordinates, and no paper bounds. The model gets only 5 joint angles, 1 gripper, and two cameras (`top` and `wrist`) inside a network-isolated sandbox, with a single prompt: `Draw a cat on the paper using the robot arm.` We ran it blind in offline MuJoCo simulation first, then swapped only the backend to run the exact same protocol on the physical SO-101 arm.

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-draw/d-real-timelapse.jpg" src="../images/so101-draw/d-real-timelapse.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Full physical blind test at 40x speed, top camera. With zero calibration and zero priors, Codex (gpt-6.3-astra) blindly picks up a flat whiteboard marker, lays down ink, recovers from slips with a reverse re-grip, keeps drawing from the top camera alone after the wrist camera drops at 497 s, and sets the marker down cleanly. Total time: 18 min 54 s.</figcaption></figure>

## 1 Experiment design and isolation architecture

Once the first three manipulation tasks worked, the natural next question was: when the task is no longer a fixed "move A to B" routine, but "draw a cat on paper", can a frontier model close the loop purely by looking at camera frames and commanding raw joint angles?

Experiment D was built around two rules: **strict information isolation**, and **one identical client protocol for both simulation and real hardware**.

### 1.1 The six calls exposed to the model

The participant starts in a fresh temporary directory inside a network-isolated OS sandbox (no access to project code, past logs, or the internet; verified that reading project paths fails with `Operation not permitted`). The directory holds only `robot.py` and a generic interface note exposing six synchronous calls:

| Call | Role | Return value / constraint |
| --- | --- | --- |
| `get_state()` | Read current arm state | Strictly proprioceptive: 5 arm joint angles (deg), gripper angle, joint limits, elapsed time; zero calibration, table height, or pen pose leakage |
| `observe("top" \| "wrist")` | Capture top or wrist view | Saves and returns path to a local `640 × 480` PNG |
| `move_joints(q, duration)` | Single joint-space move | 5-joint target vector (deg) and duration (s) |
| `move_path(points, dt)` | Joint-space trajectory | Sequence of 5-joint vectors and per-segment duration |
| `set_gripper(angle)` | Open or close gripper | Gripper model angle (increase to open, decrease to close) |
| `stop()` | Halt and exit | Holds current position and ends |

### 1.2 Host bridge and isolation boundary

The host process (`host.py`) bridges the sandbox via `uuid.request` / `uuid.reply` files:

- Reads and writes using `dir_fd` + `O_NOFOLLOW` to prevent symlink escapes;
- Caps each request at 500 KB and sanitizes single-line JSON against newline injection;
- Enforces a 110 s per-RPC timeout and a 60-minute total session limit;
- The participant never sees the backend and cannot tell whether it is talking to the MuJoCo simulator (`server.py`) or the physical arm (`real_server.py`).

## 2 Offline MuJoCo simulation blind test: from zero priors to a finished cat

We ran the first formal blind test in offline MuJoCo EGL simulation on `ka-vla` (`runs/d_agy_20261228_081340_d614/`). A sheet of white paper sits on the desk next to a black marker standing upright in a holder; the arm starts empty.

Antigravity (`gemini-4-neon-high`) ran in `--sandbox` network-isolated mode.

Total runtime was **1324.65 s (~22 minutes)** across **832 tool calls** (`371 state`, `315 move`, `83 observe`, `34 grip`, `28 path`, `1 stop`, with 53 rejected/error calls along the way). The model completed the entire sequence on its own:

1. **Discovering hand-eye mapping**: Captured top and wrist views, nudged individual joints, and inferred how joint deltas mapped to end-effector motion in image space.
2. **Grasping the marker**: Aligned over the pen holder, adjusted wrist and jaw angles across multiple observations, and pulled the marker out cleanly.
3. **Touching down and drawing**: First ink appeared at call #598 (`t = 895.5 s`). Using joint-space paths, it drew a complete sitting cat—pointed ears, eyes with pupils, nose and mouth, three whiskers per side, a collar with a bell, body, front paws, and a curved tail—totalling **1810 ink segments**.
4. **Returning the marker**: Instead of leaving the pen on the paper, it moved back over the holder, placed the marker upright back inside (`t = 1294.4 s`), cleared the arm, and called `stop()` (`t = 1295.0 s`).

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-draw/d-sim-cat.jpg" src="../images/so101-draw/d-sim-cat.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Simulation blind test (Antigravity gemini-4-neon-high), assembled from all 57 top-camera observation frames and the final render. Zero priors from empty hand to finished cat and pen returned to holder.</figcaption></figure>

![Final render from the simulation blind test (final.png): a complete sitting cat on the paper with the black marker returned upright into its holder](../images/so101-draw/d-sim-final.jpg)

## 3 Swapping in the physical SO-101: safety stack and real desk

After simulation succeeded, we left `robot.py` and the prompt untouched, swapped only the backend from `server.py` to `real_server.py`, and ran the same blind protocol on the real desk (`runs/d_real_codex_01/`).

### 3.1 Five physical safety guardrails

Because the model sends raw joint targets, `real_server.py` sits on top of `gso101.service` (the single daemon owning the serial bus and both cameras) and enforces five hard guardrails:

- **Speed ceiling**: Requests above `90°/s` are rejected; physical execution is capped at `≤ 28°/s` (~`0.49 rad/s`).
- **Cable and joint limits**: Wrist roll is clamped to `[-100°, 100°]` so the wrist USB camera cable cannot twist and tear.
- **Tabletop workspace envelope**: Every move is densified to `2°` steps and checked against calibrated fingertip height (`≥ 3.0 mm` above the table) and workspace bounds before moving.
- **Contact halt**: Servo tracking error above `contact = 5°` halts the arm safely.
- **Continuous recording and drop-proof teardown**: `gso101.film` records 30 fps `top.mp4` and `wrist.mp4` while streaming live previews to `watch.py`. On exit, `safe_teardown` captures an unobstructed `final.png` and only folds back to rest once the gripper is empty.

### 3.2 What actually happened on the real arm

On the real desk there was no pen holder and no spring compliance: a smooth-barrel Deli 6817 black whiteboard marker lay flat on the right side of the paper (the Hanoi rings, slot box, and red cube from the previous three posts sit off to the left of the green mat). The participant was Codex `gpt-6.3-astra` (default reasoning effort).

The run lasted **1134.05 s (18 min 54 s)** with **205 tool calls** (`76 observe`, `48 path`, `44 move`, `25 state`, `11 grip`, `1 stop`) and **18 safety/hardware rejections** (8 tabletop `< 3.0 mm` guards, 6 workspace boundary guards, 4 wrist-camera failures), with **zero safety incidents**.

What happened in order:

1. **Blind pickup of the flat marker and first ink (`0–140 s`)**: The model located the flat marker on the right edge of the paper. Probing downward triggered the `3.0 mm` tabletop guard 6 times safely; it adjusted its wrist pose from the rejections, picked up the flat marker around `t ≈ 122–136 s`, and put real black ink near the center of the paper.

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-draw/d-real-pickup.jpg" src="../images/so101-draw/d-real-pickup.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>First blind pickup of the flat marker and first ink attempt on the real arm, 6x speed. Left: top camera. Right: wrist camera (seconds 50–160 of the original recording).</figcaption></figure>

2. **Slip and drop (`140–410 s`)**: Physical reality hit quickly. The Deli 6817 has a slick plastic barrel, and the STS3215 gripper servo releases torque after ~1.7 s of sustained overload. As soon as the tip pressed the paper, the marker shifted in the jaws, leaving faint eye strokes before slipping out onto the left side of the paper.
3. **Autonomous recovery and reverse re-grip (`410–580 s`)**: Seeing the fallen marker to the left in the top view, the model went over and picked it back up (`t ≈ 478–489 s`). After another slip, it re-grasped the marker in the **opposite orientation** (`t ≈ 521–579 s`), finding a steeper tip angle that laid down darker, more continuous strokes.
4. **Wrist camera disconnect, top-only continuation (`497 s` onward)**: At `496.9 s`, the wrist USB camera dropped off the bus (`wrist.mp4` ended there, and four subsequent `observe("wrist")` calls failed). The model noticed the wrist feed was gone and switched to top-camera-only feedback to connect the ears and face outline.
5. **Clean finish (`1104–1134 s`)**: With a rough cat face visible and the marker still shifting between strokes, the model set the marker down to the left (`t = 1103.9 s`), moved the arm clear, and called `stop()` (`t = 1107.9 s`). The server saved an unobstructed `final.png` and folded the arm safely back to rest.

![Final unobstructed photo from the real-arm blind test (final.png): a rough cat face with stray lines from marker slips, the marker set down on the left, and the arm folded at rest](../images/so101-draw/d-real-final.jpg)

## 4 Simulation vs. real arm and the Sim2Real gap

| Metric | Experiment D sim (`d_agy`) | Experiment D real (`d_real`) |
| --- | --- | --- |
| Participant | Antigravity `gemini-4-neon-high` | Codex `gpt-6.3-astra` |
| Interface & priors | 6 raw joint + dual-cam calls, zero priors | Exact same 6 calls, zero priors |
| Initial marker state | Upright in a pen holder | Deli 6817 lying flat on right of paper, no holder or spring |
| Wall-clock time | `1324.65 s` (22 m 05 s) | `1134.05 s` (18 m 54 s) |
| Tool calls | 832 calls (53 safety rejections) | 205 calls (18 safety/HW blocks) |
| Outcome | Complete sitting cat (1810 ink segments), pen returned | Rough cat face with slip lines, top-only recovery & safe park |

Under the same zero-prior closed loop, the simulation run produced a clean cat while the real arm left a rough outline with stray slip lines. The gap is not whether the model knows how to draw a cat; it comes down to four physical bottlenecks:

- **Grip friction and servo overload release**: In simulation the pen stands in a holder, never slips in the jaws, and feels no lateral drag. On the real arm, a smooth plastic barrel in rigid jaws plus the STS3215's ~1.7 s overload torque drop causes the pen to twist or fall out whenever the tip drags.
- **Tabletop guard vs. flat pickup**: The `3.0 mm` tabletop clearance guard prevented 8 table collisions, while leaving only millimeter-level margin to pick up a flat marker resting on the mat.
- **Wrist USB camera reliability**: Repeated wrist motion flexed the USB cable until the camera disconnected at 497 s. Dual cameras let the model degrade gracefully to the top view alone.
- **Physical pacing**: With speed capped at `≤ 28°/s` and real capture latency, the real run got 205 interactions in 19 minutes compared to 832 in 22 minutes in simulation.

## 5 Limitations and next steps

This was the first real-arm blind run. It showed that the zero-prior protocol transfers safely to hardware and that the model can recover from dropped pens and a dead wrist camera on its own—but the drawing itself is still rough.

The next step is not adding local drawing rules back in, but fixing the physical setup:

1. **Better pen grip and compliance**: Add silicone grip pads on the jaws, plus a simple pen holder or spring-compliant sleeve so the STS3215 does not overload-release and the barrel does not twist.
2. **Wrist USB strain relief**: Route the wrist camera cable so long runs do not pull the USB device offline.
3. **Matched physical comparison**: Once grip and cabling are solid, run both `gemini-4-neon-high` and `gpt-6.3-astra` under the same physical desk setup.
