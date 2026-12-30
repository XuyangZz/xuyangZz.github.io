---
title: 让 Gemini 动手（二）：对准与插入——白条换到旁边的槽
subtitle: 一根 8 毫米厚的白条，要从一个 10 毫米宽的槽换到旁边那个。第一次上真机，手臂抖个不停，停在半空；不到四天以后，它自己来回换了 30 轮。
summary: 把一根白条换到旁边的槽：缝隙每边只有 1 毫米，盒子还不固定。
date: 2026-12-25
---
# 让 Gemini 动手（二）：对准与插入——白条换到旁边的槽

第二个任务听起来很小。一个白盒子，上面并排两个槽，一根白条插在左边那个。机械臂要把它拔出来，插进右边那个。

难在什么都不肯配合。白条和盒子一样白。白条厚 8 毫米，槽宽 10 毫米，每边只剩 1 毫米，而手臂标定完以后，落点还会差 2 到 4 毫米。盒子很轻，又没固定，手指一碰就滑走。

![换槽用的实物：带两个槽的盒子和白条。下面的柱子和环是下一个任务的](../images/so101-slot-swap/parts-photo.jpg)

分工和[[so101-cube-plate|第一个任务]]一样。Claude（Anthropic 的 AI）写代码、跑仿真、查数据；我量尺寸、摆盒子，每次上电前点头。没有示教数据，也没有训练任何模型。真机上做决定和动手的都是本地程序，Gemini 这回只离线看过照片。

让大模型写程序来控制机器人，并不新鲜（[Code as Policies](https://arxiv.org/abs/2209.07753)）。这次想看的是：一台小手臂，一张桌子，几乎什么都不固定，这样写出来的程序能走到哪一步。

## 它做到了什么

<ul class="timeline">
<li><time>12 月 24 日 12:01</time><span>第一次上真机。夹着白条抖个不停，然后停在半空。</span></li>
<li><time>12 月 24 日 18:49</time><span>第一次完整换槽，一次就插进去了。</span></li>
<li><time>12 月 26 日</time><span>发现仿真里的肘比真机顺得多，把插入动作重做。</span></li>
<li><time>12 月 28 日 00:52</time><span>没人看着，开始连换 30 轮。01:29 全部做完。</span></li>
</ul>

从定下方案到第一次完整换槽，用了 25 个小时。最后那一项是 30 个来回，也就是 60 次换槽，全部完成，一个来回大约 48 秒。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/rounds30.jpg" src="../images/so101-slot-swap/rounds30.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>真机连续 30 轮，头顶相机，30 倍速。中途几次把白条放到桌面上：它发现白条歪了，放下重新抓齐。</figcaption></figure>

比数字更值得说的，是中间那些小事。一开始盒子摆的位置不好，它捏着还插在槽里的白条当把手，把盒子拖到好下手的地方。中途有 4 次没插到位，它自己发现，自己修好。最后几分钟腕部相机掉了线，它改用头顶相机接着做。

### 盒子会跑，那就推着走

最早的办法是在原来的槽里晃一晃白条：两边都碰到槽壁，正中间就是槽的位置。前提是盒子不能动。用双面胶能把它粘住，但没有粘。不固定本来就是为了难一点，何况盒子还要挪着换位置试。

盒子一松开，这招就失灵了。白条往槽壁一推，盒子跟着跑，手上什么也感觉不到。仿真里 28 个随机摆法，一次都没成。

后来反过来利用它会滑这件事。夹着白条往一边推，推得比缝隙远，槽壁就一定贴上了白条。顺着槽推一下，横着推一下，槽在哪就定了，不需要感觉到任何力。盒子被带到了哪儿，按关节读数算就行：碰不到槽壁它就不动，碰到了它就跟着走。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/loose.jpg" src="../images/so101-slot-swap/loose.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>仿真，同一个摆法，黄框是盒子原来的位置。旧方法等着槽壁来挡，盒子却跟着转；新方法推着盒子走，再算它停在哪。</figcaption></figure>

同样 28 个摆法，全部成功。真机上拿关节记录一算，盒子最后的位置和照片里看到的只差 2 毫米。

### 白条看不见，就看阴影

白条和盒子一样白，从上面看是一整片。原来打算在白条顶上贴一小块蓝胶带，先试了试不贴，结果行得通。

白条看不出来，空着的槽看得出来：槽底有阴影。哪个槽暗，哪个就是空的。

![真机照片的特写。空槽是灰的，白条旁边只有一道影子](../images/so101-slot-swap/white.jpg)

Gemini 在这儿栽过一次：直接看原图，6 次里有 1 次把空槽的灰色槽底当成了白条。把特写的对比度拉高再给它看，2 次都认对了，包括认错的那张。

### 最后合一下手指

缝隙只有 1 毫米。没对准的话，白条一头会搭在槽口上，手继续往下压，白条就在手指间歪过去。手的高度到了，程序便以为插好了。

照片也帮不上忙。仿真里故意放偏 2 到 3 毫米，试了 12 次，白条全歪着，程序看照片却有 7 次认成插好了。

办法很土。松手以后，手抬到刚好高过白条的地方，合一下手指。插到底的，合个空；歪着的会高出一截，一定夹得到。那 12 次全抓出来了。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/lean.jpg" src="../images/so101-slot-swap/lean.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>仿真，盒子画成了透明的。右边故意放偏 2 毫米：手的高度对了，合一下手指才发现白条是歪的。</figcaption></figure>

## 它在哪里翻过车

### 第一次上真机：抖个不停，停在半空

第一次上真机只练一半：拔出来，再放回原来的槽。站在旁边看到两件事。手臂夹起白条以后一直抖，盒子也跟着抖；接着它夹着白条停在半空，不动了。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/first.jpg" src="../images/so101-slot-swap/first.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>第一次真机。左边是手腕上的相机，右边是同一时刻手的高度。抖动、误判、站着不动，都在这一段里。</figcaption></figure>

停住是一道检查惹的祸。那时白条其实已经插到底了，程序还要往下压一压，看下面有没有东西托着。可底座没固定，一压就翘，关节读数显示手又低了约 7 毫米。程序以为下面是空的，把插好的白条又拔了出来，停下来等人。

![往下压的那两秒，动的是底座，不是桌面](../images/so101-slot-swap/press-zh.svg)

这道检查后来删掉了。插没插到底，交给松手后合的那一下。

### 抖，是因为走走停停

当时手臂是一小下一小下地推，每一步都停得很准，连起来却是走走停停。从提起到拔出花了 13.1 秒，手来回白走了 108 毫米，将近一半的时间停着。

从这次的记录里重新量了关节摩擦，肩和肘是原先估计的近三倍。于是换成连续的走法：起步前先把托住手臂的力给够，往哪边走就提前补上哪边的摩擦，哪个关节落后了，整条路就放慢等它。提起到拔出变成了 2.5 秒。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/shake.jpg" src="../images/so101-slot-swap/shake.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>两次真机并排，从夹住白条开始，真实速度，按关节记录重放。左边还没拔出来，右边已经插好、松手了。</figcaption></figure>

### 仿真里的肘太顺了

改完当天傍晚，真机一次就换过去了，仿真里跑了一百多次也全部成功。看起来没问题。

问题是真机的肘比仿真里涩。要用约两倍于滑动摩擦的力才能起步，一起步就跳一下。盒子跟着晃，插到一半的白条会被带出来。

把仿真里的肘调得和真机一样涩，再把盒子、摩擦、相机歪角这些都在真机可能的范围里随机取（这叫[域随机化](https://arxiv.org/abs/1703.06907)），重测 24 日上真机的那一版：49 次只成了 23 次。

改了五处：

- 盒子附近不动肘，全靠肩和手腕。
- 插之前在槽口上方停一下。腕部相机里白条下沿和槽口一起看得见，量出差多少再下。
- 先往里送 4 毫米，手沉得够多才插到底，不够就抬起来重看。
- 盒子被碰走了，就把白条挪到一边，用头顶相机重新找。
- 腕部相机会被线拽歪几度，每次夹住白条以后顺手校一次。

同样的随机条件下，新版本 416 次全成，换一次从 26.5 秒缩到 17 秒。没人看着的那 30 轮，用的就是它。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/wrist-look-zh.jpg" src="../images/so101-slot-swap/wrist-look-zh.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>仿真，同一个摆法，肘一样涩。左边是 24 日的版本，右边是现在的版本，右上角是腕部相机看到的画面。</figcaption></figure>

## 我怎么看

**仿真比真机顺，成功率就不作数。** 仿真里没画进去的涩和松，到了真机上一样会把事情搞砸。

**自己加的检查也会骗人。** 往下压那一下本来是为了更稳，结果把插好的白条拔了出来。加一道检查之前，得先想想它会被什么骗到。

**看不出来的，就摸一下。** 歪着的白条，照片分不出来，手指合一下就知道。

**不固定，反而逼出了更好的办法。** 把盒子粘牢，晃一晃找槽壁就够用了，可每次挪盒子都得重新粘。不粘，才有了推着走、边走边算。

## 接下来

- **让 Gemini 来指挥。** 真机上的换槽还没交给它决定。接上以后，它拿到盒子的特写和任务指令，回答白条在哪个槽、要移到哪个槽；和本地识别对不上，手臂就不动。
- **换位置、换方向。** 现在盒子要正对底座，或者顺时针转着放，逆时针那一侧还没放开。
- **量一量盒子和桌垫。** 盒子多重、桌垫多滑，现在还是估的。

下一个任务是[[so101-ring-stack|把环套到柱子上]]。

## 参考和致谢

- Liang 等，[Code as Policies: Language Model Programs for Embodied Control](https://arxiv.org/abs/2209.07753)，ICRA 2023。
- Tobin 等，[Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World](https://arxiv.org/abs/1703.06907)，IROS 2017。
- 视频里手臂的三维模型来自 [TheRobotStudio 的 SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) 和 Ekumen（Apache-2.0）。离线看照片用的是 Gemini Robotics-ER 2 预览版，仿真用的是 MuJoCo。

<details class="more">
<summary>细节：本地程序的规则、Gemini 的权限、问题清单和数据</summary>

#### 一次换槽的顺序

拍照，夹住白条露在外面的那一截，提起一半，推着盒子走一点，拔出来，移到旁边的槽上方，看一眼对准，插到底，松手，合一下手指检查，再拍一张确认。

#### 本地程序的规则

规则是 Claude 写的程序，不是学出来的模型。

| 层 | 具体规则 |
| --- | --- |
| <span style="white-space:nowrap">认东西</span> | 认出盒子在哪、朝哪，白条在哪个槽：按量好的尺寸在照片里找盒子；哪个槽里有阴影，哪个就是空的 |
| <span style="white-space:nowrap">决定</span> | 固定程序：移到空着的那个 |
| <span style="white-space:nowrap">动手</span> | 推着盒子让槽壁贴住白条，按关节读数推算盒子挪到哪；盒子附近不动肘；槽口上方用腕部相机量偏差，对准再插 |
| <span style="white-space:nowrap">检查</span> | 先往里送一点，看手沉了多少，够了才插到底；松手后手抬到刚好高过白条，合一下手指：合空了才算插到底 |
| <span style="white-space:nowrap">核对</span> | 再拍一张：白条在目标槽里，盒子挪动不超过 25 毫米 |
| <span style="white-space:nowrap">护栏</span> | 和第一个任务一样 |

![盒子和白条的尺寸，我用卡尺量的](../images/so101-slot-swap/size-zh.svg)

![推得比缝隙远，槽壁自己会贴过来](../images/so101-slot-swap/push-zh.svg)

#### Gemini 的权限

接上 Gemini 以后，它拿到的是盒子周围一张对比度拉高的特写、任务指令和前面几步的结果，回答白条在哪个槽、要移到哪个槽、为什么。它不碰动作；它说的和本地识别对不上，手臂就不动。

给它的说明里专门写了一句：灰色的长方形是空槽，不是白条。真机上还没有让它指挥过这个任务。

#### 遇到过的问题

| 问题 | 怎么解决 |
| --- | --- |
| 仿真里盒子每次都摆在同一个地方，太简单 | 位置和角度每次都随机 |
| 白条和盒子一样白，从上面看不见 | 不贴胶带：看哪个槽里有阴影 |
| Gemini 把空槽的灰底当成了白条 | 给它看拉高对比度的特写 |
| 盒子放得太远，手臂夹不到 | 把盒子挪近，再画出能放的范围 |
| 盒子没固定，碰不到槽壁，找不到槽 | 不粘盒子，改成推着它走，再推算位置 |
| 手臂抬起来会扫到正前方的盒子 | 先拍照，挡路就不动 |
| 白条一头搭在槽口上，程序却报成功 | 瞄得更准，松手后合一下手指检查 |
| 手臂夹着白条停在半空不动 | 是一道检查误判了，删掉 |
| 手臂一直抖，盒子也跟着抖 | 提前补上摩擦和重量，一口气走完 |
| 夹之前在盒子上方白停了 3 秒 | 去掉 |
| 真机的肘比仿真里涩，一跳就把白条带出来 | 盒子附近不动肘 |
| 插之前不知道对没对准 | 腕部相机看一眼，沉不下去就抬起来重看 |

还有两个小坑是在仿真里碰到的：仿真软件的默认设置会让夹着的白条自己慢慢歪；盒子差不多横过来时，程序会把左槽和右槽弄反，把白条放到盒子外面。

#### 真机：第一次和改完以后

| | 第一次（12:01） | 改完以后（18:49） |
| --- | --- | --- |
| 做了什么 | 拔出来，放回左槽 | 从左槽换到右槽 |
| 从提起到拔出 | 13.1 秒 | 2.5 秒 |
| 这一段手来回白走 | 108 毫米 | 10 毫米 |
| 从夹住到插到底 | 34 秒 | 8 秒 |
| 其中停着不动 | 19 秒 | 2 秒 |
| 插到底以后 | 误判，又拔出来，停了 2 分钟 | 松手，检查，拍照确认 |
| 盒子最后挪了多远 | 3 毫米 | 5 毫米 |

![从夹住到插到底，两次真机的时间](../images/so101-slot-swap/time-zh.svg)

省下的 26 秒里，三分之二是不再停顿省出来的，不是动得更快。

![真机关节记录，手走过的路。左边的锯齿就是抖动](../images/so101-slot-swap/path-zh.svg)

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/hero.jpg" src="../images/so101-slot-swap/hero.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>真机第一次完整换槽。左边是手腕上的相机，右边按同一时刻的关节记录重放，白条涂成了橙色。从去夹到拍照确认，29 秒。</figcaption></figure>

#### 仿真对比

盒子的位置和重量、桌垫摩擦、肘有多涩、相机歪多少，每次都在真机可能的范围里随机取。

| | 24 日真机那版 | 现在的版本 |
| --- | --- | --- |
| 换槽成功 | 49 次成 23 次 | 416 次全成 |
| 一次就插进 | 没统计 | 413 次 |
| 换一次用时 | 26.5 秒 | 17 秒 |
| 最长一次停着不动 | 3.6 秒 | 0.8 秒 |

白条提在空中时把盒子碰走 0.5 到 2.5 厘米，32 次里有 31 次自己找了回来。连着换 10 次，做了 8 组，全部成功。腕部相机不能用时改用头顶相机，48 次全成。

推着走再推算位置，仿真里盒子一共被带着走了 5 到 7 毫米，算出来的位置最多差 0.8 毫米，都在缝隙以内。

![仿真，52 个随机摆法。不推算，每次都会差 5 到 7 毫米](../images/so101-slot-swap/drag-zh.svg)

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-slot-swap/random.jpg" src="../images/so101-slot-swap/random.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>仿真，4 个随机摆法一起放。位置、角度、从哪个槽出发都不一样。</figcaption></figure>

![仿真。从上面看，右槽里都是一片白；从侧面看，一根插到了底，一根歪着](../images/so101-slot-swap/upview.jpg)

#### 盒子能摆在哪

盒子可以随便挪，但不是哪里都行。手臂要竖直往下夹，最远只能到 25 厘米左右。手臂折叠着的时候手指离桌面很低，一抬起来会扫到正前方的东西，所以每次先拍一张，盒子挡路就不动。

![画在桌面照片上的摆放范围。正前方空着，因为手臂抬起来会扫到](../images/so101-slot-swap/area.jpg)

</details>
