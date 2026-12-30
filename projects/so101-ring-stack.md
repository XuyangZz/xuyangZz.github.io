---
title: 让 Gemini 动手（三）：套环与扶正——汉诺塔
subtitle: 一根没固定的柱子，两个环，每侧只有半毫米的缝，手臂自己却会差两三毫米。第一次上真机两个环都套上了，看了录像才知道，高环那一下是运气。
summary: 把两个环套到一根没固定的柱子上；倒了，它自己扶起来。
date: 2026-12-26
---
# 让 Gemini 动手（三）：套环与扶正——汉诺塔

第三个任务像汉诺塔的开头：桌上一根柱子、一个扁环、一个高环，机械臂要先套大的，再套小的。

难在三个地方。间隙小：孔 10 毫米，柱子 9 毫米，每侧只留 0.5，而手臂的定位误差有 2 到 3 毫米。什么都不固定：柱子连底座估计只有十几克，碰一下就歪，推一下就跑。最后一步还看不见：环一到柱子上方，头顶的相机就被手挡住了。

![三样零件的剖面，单位毫米，尺寸是我量的。孔 10，柱子 9，每侧只留 0.5](../images/so101-ring-stack/parts-zh.svg)

![换槽和套环用的实物。上面是带两个槽的盒子和白条，下面是套环任务的柱子和环](../images/so101-slot-swap/parts-photo.jpg)

分工和[[so101-cube-plate|第一个任务]]一样：Gemini 看照片决定下一步，本地程序动手，Claude 写代码、跑仿真、查数据，我摆东西、量尺寸、守着电源。同样没有示教数据。

## 它做到了什么

<ul class="timeline">
<li><time>12 月 24 日 20:00</time><span>开始写代码。</span></li>
<li><time>12 月 25 日 08:16</time><span>第一次上真机，两个环都套上了。</span></li>
<li><time>12 月 26 日清晨</time><span>动作改过以后又套上两次，第二次由 Gemini 指挥。</span></li>
<li><time>12 月 26 日下午</time><span>自己套、自己取下来、换地方再套：36 轮，31 轮完整。</span></li>
<li><time>12 月 27 日早上</time><span>零件倒了，它自己扶起来。</span></li>
<li><time>12 月 28 日 06:03</time><span>又跑了一夜，29 轮。最后那版 12 轮成了 11 轮。</span></li>
</ul>

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/cycles31.jpg" src="../images/so101-ring-stack/cycles31.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>26 日那 31 轮完整的循环，40 倍速，头顶相机。左上角是第几轮。</figcaption></figure>

比轮数更值得说的，是它怎么对付意外。扁环翻过来像硬币一样立在桌上，它自己推倒。整摞倒了，它抓着高环一次扶起来。有一回环在半路被人拿走，换了个地方放下，它自己找过去接着套。

### 对不准，就不去对准

最直接的办法，是把环举到柱子正上方松手。仿真里试了 40 次，只套上 8 次。误差一超过 1.3 毫米就再没成功过，而误差的中位数是 1.9 毫米。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/straight.jpg" src="../images/so101-ring-stack/straight.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>仿真。孔偏了 1.9 毫米，环搁在柱头上，滑了下去。</figcaption></figure>

办法是把环歪过来 38 度，低的一边放到柱顶以下 3 毫米，从柱子内侧往外拉，边拉边左右摆。孔的低边像小半个杯子，柱子差几毫米也会被兜进来，再把环放平。

<figure><video controls autoplay muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/scoop.jpg" src="../images/so101-ring-stack/scoop.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>同一套动作套扁环：左边是仿真，右边是真机的腕部相机。柱子从孔里穿出来，就是兜住了。</figcaption></figure>

放平以后柱子多半已经被拉歪，环送不下去。只要往回收 4 毫米，柱子自己站直，环就滑下去了。同样 56 次，一次套上的从 30 次变成 55 次。

### 没兜进去，就在原地摸索

兜偏了不用从头来。环停在柱子上方，用腕部相机看清差多少，原地挪一点再试；哪里套上过记下来，下次先去那里。环搁在柱头上，就按看到的偏差挪过去，再一毫米一毫米地试。仿真里给手臂加上固定的误差，72 个环套上的从 57 个变成 71 个，套到第六个环时基本一次就中。

### Gemini 指挥的那一次

12 月 26 日早上，把“决定”交给 Gemini，动作不变。跑之前加了一条检查：往下放之前和之后各拍一张，看手臂底座的前脚。脚动了，说明环搁在柱头上，不许松手。

它被调用了 3 次，三次都对（原文是英文）：

| 次 | 看到 | 决定 | 理由 |
| --- | --- | --- | --- |
| 1 | 柱子是空的，两个环在桌上 | <span style="white-space:nowrap">套扁环</span> | 任务要求大的在下面，所以先套扁环 |
| 2 | 扁环已在柱子上，高环在桌上 | <span style="white-space:nowrap">套高环</span> | 扁环套好了，现在把高环套在上面 |
| 3 | 扁环在下，高环在上 | <span style="white-space:nowrap">完成</span> | 两个环按正确顺序套好了 |

两个环都套上了，一共 102 秒。扁环第一次没套进去，松手后空夹一下发现环没掉下去，放回桌上重新夹，多花了约 25 秒。每次决定要多停 5 秒左右；手上的动作是同一套程序生成的，看起来一样顺。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/gemini-run.jpg" src="../images/so101-ring-stack/gemini-run.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>Gemini 指挥的这一次，真实速度。中间停的几秒，是它在看照片决定下一步。左边是头顶相机，右边是腕部相机。</figcaption></figure>

### 倒了就扶起来

两根手指捏着零件，只能让它跟着手转，所以分两步。先竖直朝下捏起躺着的零件，转手腕，让它顺着手臂的方向躺下。再斜着捏住它往前走，边走边往另一头倾，让零件转 60 度左右，底端朝下。碰到桌面就松手，剩下的靠自重站正：高环歪不到 36 度、柱子歪不到 53 度，都能立回来。

扁环立在边上就推倒，滚远了就把手往前倾着捏回来，挨得太近就先挪走一个。同一样东西连着两次没收拾好，才停下来等人。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/tidy.jpg" src="../images/so101-ring-stack/tidy.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>第一次真机自动收拾，3 倍速：先扶高环，再扶柱子，一共 154 秒。左边是头顶相机，右边是腕部相机。</figcaption></figure>

整摞倒下是另一回事。第一版把环一个一个抽下来，真机上抓起、放下，反复了约 6 分钟，只好停掉。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/stack-fail.jpg" src="../images/so101-ring-stack/stack-fail.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>第一版处理整摞倒下，10 倍速：抓住高环往外抽，抽不开，放下再来。</figcaption></figure>

后来改成抓住高环，连整摞一起扶。它重心低，离直立 20 度左右就能自己站稳。头两次还是没立住：手往里收了两三厘米就停了，腕部相机顶到了手臂自己的底座。把手腕转 180 度让相机朝外，手能多收进约 4 厘米；再加一条：每段动作没走完就不松手。之后一次就扶起来了，两个环还套在柱子上。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/stack-up.jpg" src="../images/so101-ring-stack/stack-up.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>改过以后，整摞倒下一次扶起来，真实速度。左边是头顶相机，右边是腕部相机。</figcaption></figure>

## 它在哪里翻过车

### 第一次成功里有运气

12 月 25 日早上，两个环都是一次套上，63 秒，照片核对也通过了。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/hero.jpg" src="../images/so101-ring-stack/hero.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>第一次在真机上套完两个环，真实速度，约 1 分钟。左边是头顶相机，右边是腕部相机。</figcaption></figure>

但套完高环以后，柱子离原来的地方有将近 3 厘米。

![套之前、套完扁环、套完高环。黄圈是柱子原来的位置](../images/so101-ring-stack/photos.jpg)

把录像一帧一帧地看，松手之前高环下面还露着一截柱子，环在手指间往上滑了约 1 厘米，整条手臂往后仰，一松手又弹回去。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/tip.jpg" src="../images/so101-ring-stack/tip.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>真机，真实速度。左边的黄线不动，手臂先往后仰，松手后弹回来。右边的高环在手指间往上滑，松手后才自己掉下去。</figcaption></figure>

高环卡在了柱头上，程序还在往下压。底座只是放在桌上，手伸出去以后，往下顶两三牛顿，底座前端就会翘起来。这时关节照样在转，程序按关节算，以为手下去了 24 毫米，其实只下去了 8 毫米。环是松手以后自己掉下去的，这一下把柱子震开了。

![真机记录。蓝线是从录像里量的：底座离相机越近，看起来越大。松手以后，两条线又重合了](../images/so101-ring-stack/height-zh.svg)

仿真里上百组都没报过错，因为仿真里的底座是钉死的。改成只是放着以后，问题马上出现：100 个环里只有 76 个一次套上，底座最多翘到 11.5 度。

改法是不使劲。人套环也不会往下压：孔套进柱子以后手指松开一点，环自己掉到底，再抬高空夹一下，什么都没夹到才算下去了。松手之前怎么知道没搁在柱头上？让手臂和自己比：兜之前在空中往下放 8 毫米，把使的劲记下来，之后多出来的就是顶在东西上。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/pair.jpg" src="../images/so101-ring-stack/pair.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>仿真，同一个摆法，照片同样偏外 3 毫米。上面是旧动作，下面是新动作。左上角是底座翘起的角度。</figcaption></figure>

### 高度对了，环却在柱子外面

程序原来靠高度判断套没套好。有一组特意加难的仿真，兜到一半卡住了，环还在柱子内侧，程序照样往下送。环落在柱子旁边，搁在扁环上，而扁环顶面正好是高环套到底时该在的高度。一量对得上，就松了手。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/fake.jpg" src="../images/so101-ring-stack/fake.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>仿真里的假成功。环落在柱子旁边，高度却正好对，一松手就倒了。</figcaption></figure>

现在每一段动作都要确认走完，没走完就抬起来重来。同样的难题，13 组里从成功 4 组变成 12 组，假成功从 2 次变成 0。

### 看不见，对不上

真机第一步只拍照。扁环和柱子认出来了，高环没有：桌垫反光的地方发灰，和白色的环差不多。加上“比周围亮得多”这一条就好了。

![左：真实照片。中：原来的规则，高环缺了一大块。右：加上亮度以后](../images/so101-ring-stack/glare.jpg)

接着抓起扁环再放回去，每次都比原来靠外 3 毫米：照片算出的位置，比手的位置偏外。

![抓起来再放回去，前后两张真实照片交替，黄线不动](../images/so101-ring-stack/offset.gif)

底座没固定，碰一下标定就旧了，所以让机械臂自己量：拿扁环在空地上放几次，每次拍一张，比较手以为放在哪、照片看到在哪。连着做很多轮以后又发现，左右方向上照片和手臂还差约 1.6%，零件分在两侧时约 4 毫米，而兜环只容得下 2 到 3 毫米。现在放 9 个地方，偏移、转角、左右比例一起量，约 3 分钟。

### 做多了才冒出来的毛病

26 日那 36 轮里有 5 次失败，都很普通：串口收到一个坏数据包，程序整个停住；扁环像硬币一样立在边上；取环时捏得太高，把柱子拖翻；拖的时候手压着桌垫，柱子没拖到位；扁环没套进去就松了手。每一个当晚都改成了代码。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/fails.jpg" src="../images/so101-ring-stack/fails.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>其中三次，2 倍速：1 扁环没套进去就松了手，滚到一边；2 扁环立在了边上；3 取环时把柱子拖翻了。左边是头顶相机，右边是腕部相机。</figcaption></figure>

### 一次危险的下压

27 日早上，扁环卡在柱子上，手臂把柱子连底座一起提了起来，以为手里只有一个环，又往下压了 4 秒，当场停掉。

当天给所有往下的动作限力。第一版在仿真里基本没起作用：它等手落后 3 毫米才算碰到，可底座先翘了，关节照样在走。改成几个关节一起稍微落后就立刻退回 10 毫米，再下一次，两次停在同一高度才算真碰到。仿真里 247 次撞击停住了 246 次。

那一夜连着跑，又查出几件事。夹爪合上 1.7 秒后只剩四分之一的力；腕部相机掉线以后，程序拿着旧照片判断，连着 10 次说柱子不在环里；判断扁环夹歪没有的规则老是误报，换成了一个只有 34 KB 的小分类器，这是整套系统里唯一学出来的东西。

## 我怎么看

**成功了也要看录像。** 环套上了，照片核对也通过了，只看结果就是一次成功。毛病都在过程里。

**仿真里少了什么，就看不到什么错。** 第一个任务少的是关节摩擦，这次少的是会翘的底座。

**关节读数有个前提：底座没动。** 前提不成立时它不会报错，只会给一个错的数，得有另一双眼睛核对。

**能不使劲，就不使劲。** 重力已经够把环送到底了。

**让它从不出错很难，让它出了错自己收拾更实在。**

## 接下来

- **边跑边碰倒东西。** 改过以后仿真里 80 轮全部做完，真机上还没这样测过。
- **让 Gemini 指挥连做和收拾。** 现在都是本地程序决定。
- **三根柱子。** 现在只有一根，真正的汉诺塔要三根，把环挪来挪去。

## 参考和致谢

- Liang 等，[Code as Policies: Language Model Programs for Embodied Control](https://arxiv.org/abs/2209.07753)，ICRA 2023。
- 视频里手臂的三维模型来自 [TheRobotStudio 的 SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100) 和 Ekumen（Apache-2.0）。看图做决定用的是 Gemini Robotics-ER 2 预览版，仿真用的是 MuJoCo。

<details class="more">
<summary>细节：本地程序的规则、Gemini 的权限、问题清单和数据</summary>

#### 本地程序的规则

规则是 Claude 写的程序。整套系统里只有判断扁环有没有夹歪那一处是学出来的。

| 层 | 具体规则 |
| --- | --- |
| <span style="white-space:nowrap">认东西</span> | 按量好的尺寸套轮廓；零件全是白的，在绿垫子上靠“不够绿”和“比周围亮”找；躺倒的、立在边上的也按轮廓认；扁环夹歪没有，用小分类器看腕部画面 |
| <span style="white-space:nowrap">决定</span> | 固定程序：先扁环，后高环；每套一个拍照核对；有东西倒了、滚远了或挨得太近，先收拾再套 |
| <span style="white-space:nowrap">动手</span> | 环歪 38 度，低边伸到柱顶下约 3 毫米，从柱子内侧往外拉，边拉边左右摆；放平以后几乎不使劲地往下放；没兜进去就在原地看清再试 |
| <span style="white-space:nowrap">松手</span> | 环套下去至少 4.5 毫米（一路没碰到东西就继续送到 6.5 毫米），腕部相机里柱头在孔里，头顶照片里底座前脚没动；松手后空夹一下，确认环掉下去了 |
| <span style="white-space:nowrap">核对</span> | 再拍一张，环在柱子上、顺序对 |
| <span style="white-space:nowrap">收拾</span> | 捏住倒下的零件，斜着立起来再松手，让它自己站正 |
| <span style="white-space:nowrap">护栏</span> | 和第一个任务一样；往下的动作都限力；连着失败两次就停下问人 |

连着做很多轮时还有一套护栏：舵机到 52 °C 就折好歇着，凉到 44 °C 再接着做；连着 3 轮没套好、环取不下来或者照片看不清，就停到一边等人。

#### Gemini 的权限

换上 Gemini，只换掉“决定”那一层。它拿到的是手臂够得着那块桌面的照片（裁下来放大）、任务指令“把两个环都套到柱子上，大的在下面，小的在上面”、从上面看柱子和环是什么样子的说明，以及前几步的结果。

它交回：看到了什么、柱子上已经有哪些环、下一步（套一个环、完成、请人帮忙）、环和柱子在照片上的点、理由。它说柱子上有什么，必须和本地识别一致；两个点离本地认出的位置要在 28 像素（约 22 毫米）以内。对不上，手臂不动。动作同样不归它管。

它指的 4 个点和本地识别差 0.7 到 3.7 毫米。连着做很多轮和收拾倒了的东西，都由本地程序决定：30 轮要问它 90 次，超过每天 20 次的免费额度。模型外面这层程序就是它的 harness（为什么这么说，见[[so101-cube-plate|第一篇]]）。

#### 遇到过的问题

| 问题 | 怎么解决 |
| --- | --- |
| 举到正上方松手，40 次只套上 8 次 | 把环歪过来，用孔的低边去兜柱子 |
| 柱子被带歪，环送不下去 | 往回收 4 毫米，等柱子站直 |
| 环落在柱子旁边，程序却说套好了 | 动作没走完，就不往下送 |
| 真实照片里，高环缺了一块，认不出来 | 桌垫反光的地方，改用亮度来分 |
| 照片算出的位置比手偏外 3 毫米 | 让机械臂自己量、自己改 |
| 往下压时底座翘起来，程序以为到底了 | 不再往下压，让环自己掉下去 |
| 仿真里的底座是钉死的，一直没报错 | 仿真里的底座也改成只是放着 |
| 取环时把柱子拖翻了 | 改成捏住底座拖 |
| 照片和手臂的左右比例差一点 | 自动校准连比例一起量 |
| 零件一倒，只能停下来等人 | 自己扶起来 |
| 整摞倒下以后扶不起来 | 手腕转 180 度，让相机朝外 |
| 扁环卡在柱子上，手臂提起柱子还往下压 | 往下的动作都限力 |
| 夹爪合上 1.7 秒后力掉到四分之一 | 隔一会儿松开一点点再合上 |
| 腕部相机掉线，程序拿旧照片判断 | 先确认照片是新拍的 |
| 摩擦让关节一直落后，空中也当成碰到了 | 只看落后有没有越来越大 |

两条要求一直没变：零件一样都不许固定；真机每动一次，两个相机都要录下来。录像本来是为了写博客，后来成了找问题的主要依据。

#### 仿真：旧动作和新动作

同样的 50 组摆法，包括手腕歪 1 度、照片偏外 3 毫米、关节更涩和更滑几种情况：

![100 个环的结果，仿真。旧动作有 2 个没套上，新动作有 3 个是重试后套上的](../images/so101-ring-stack/outcomes-zh.svg)

| | 旧动作 | 新动作 |
| --- | --- | --- |
| 两个环都套好 | 49 组 | 50 组 |
| 一次就套上 | 76 个环 | 97 个环 |
| 底座翘起超过 1 度 | 7 组 | 2 组 |
| 底座最多翘起 | 11.5 度（仿真的上限） | 2.0 度 |

#### 自动校准

![仿真，故意让照片偏外 3 毫米、偏右 2 毫米。蓝点是手以为放的位置，箭头指向照片看到的位置，放大 10 倍。灰圆是柱子和高环](../images/so101-ring-stack/aim-zh.svg)

手指合拢只会把环在夹的方向上夹正，所以手腕隔一次转 60 度，前后左右就都量得到。

#### 第二次真机和一个完整的循环

12 月 26 日早上 5 点 50 分先自动校准：量出照片比手偏前 1.9 毫米、偏左 1.8 毫米。接着用新动作完整跑一遍，74 秒。扁环一次套上；高环第一次停在柱顶以下约 6 毫米，其实已经套在柱子上，程序却当成搁在柱头上，换地方找了一遍，第二次才套上。底座一次也没翘。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/second-run.jpg" src="../images/so101-ring-stack/second-run.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>第二次真机运行，用新动作，真实速度。左边是头顶相机，右边是腕部相机。</figcaption></figure>

连着做的时候，套上两个环约 50 秒，取下来约 45 秒。重新标定以后，扁环 28 次里有 27 次一次套上，高环 27 次里有 21 次。26 日真机上 63 次真的套进去的，腕部相机里柱头离孔中心都在 6.1 毫米以内；没套进去就松手的那次是 7.6 毫米，现在超过 9 毫米（环还没送到位时超过 6.8 毫米）就不松手。

<figure><video controls muted loop playsinline preload="metadata" poster="../images/so101-ring-stack/cycle.jpg" src="../images/so101-ring-stack/cycle.mp4" style="display:block;width:100%;border-radius:6px"></video><figcaption>一个完整的循环，真实速度：套上两个环，再自己取下来摆好。左边是头顶相机，右边是腕部相机。</figcaption></figure>

</details>
