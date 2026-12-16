---
name: game-forge
description: 游戏生成插件：把想法变成可直接游玩的单文件 HTML5 小游戏，内置 4 套打磨模板（霓虹打砖块、星海穿梭、霓虹贪吃蛇、水果记忆翻牌）与生成/校验 CLI。Use when the user asks to create, generate, prototype, or remix a playable mini game, H5 game, browser game, arcade game, game jam entry, or 游戏 / 小游戏 / 网页游戏 / 生成游戏.
---

# Game Forge — AI 游戏生成工作流

目标：一条指令交付**打开就能玩**的单文件 HTML5 游戏。零依赖、可离线、键盘和触屏都能玩、有开始与重开、有计分与难度递进。

插件根目录下的 `gamegen.py` 是配套 CLI，`templates/` 是 4 套完整可玩模板。

## 什么时候用

- 用户要「做一个/生成一个 XX 小游戏」、H5 游戏、网页小游戏、game jam 原型
- 想把一个玩法点子快速做成可玩 demo，或给现有模板换主题、加机制
- 需要一个游戏落地页合集（`gallery` 可一键生成）

## 生成流程（照着做）

1. **一句话设计稿**（不要写长文）
   - 核心动作（移动/反弹/闪避/配对）、目标、失败条件、一个差异化小机制
   - 用户没说主题就自己定一个合理主题继续做，不要反复追问
2. **选起点**：先 `python gamegen.py list`，用最接近的模板；没有合适的再按下方「从零生成」架构手写
3. **生成或改写**
   - 套模板：`python gamegen.py new <template> --out <dir> --title "标题"`，然后直接改 `<dir>/index.html`
   - 换皮/加机制：保留状态机、输入、存档、重开这些骨架，改主题色、参数和规则
4. **自检**：`python gamegen.py validate <文件或目录>`，必须 0 个错误；有警告也尽量消除
5. **交付**：告诉用户文件位置、双击即可玩、操作方式和玩法亮点

## 从零生成的硬性规则

- **单文件**：HTML/CSS/JS 全部内联；禁止 CDN、外链字体、外链图片、`fetch`
- 必须有 `<meta name="viewport" content="width=device-width, initial-scale=1">` 与 `lang="zh-CN"`
- 必须有 `<title>`、`<canvas>`（或 DOM 游戏根 `data-game-root`）、内联 `<script>`
- 必须有：开始界面、游戏中、结束界面、**重新开始 / 再来一局**按钮
- 输入至少覆盖：键盘 + 鼠标/触摸；触屏不能依赖 hover 或右键
- 计分、最高分用 `localStorage` 保存，读写包在 `try/catch` 里
- 动画用 `requestAnimationFrame`，每帧 `dt` 要夹紧：`dt = Math.min(0.05, (now - last) / 1000)`
- 防止方向键/空格滚动页面：处理按键时 `e.preventDefault()`
- 无 `console.error`、无未捕获异常；用户不操作时画面也要正常显示

## 推荐代码骨架

```js
(() => {
  'use strict';
  const canvas = document.getElementById('game');
  const ctx = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  let mode = 'ready'; // ready | playing | over
  let last = performance.now();
  const keys = new Set();

  function reset() { /* 重置分数、实体、计时器 */ }
  function start() { reset(); mode = 'playing'; hideOverlay(); }
  function gameOver() { mode = 'over'; saveBest(); showOverlay(); }

  function update(dt) { /* 输入 → 物理/规则 → 碰撞 → 难度递进 */ }
  function draw() { /* 背景 → 实体 → 粒子 → 文字 */ }

  function loop(now) {
    const dt = Math.min(0.05, Math.max(0, (now - last) / 1000));
    last = now;
    if (mode === 'playing') update(dt);
    draw();
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);
})();
```

DOM 类游戏（翻牌、消除、数独）用 `data-game-root` 标记根节点，用事件委托和 CSS 过渡，不需要 canvas。

## 四套模板与调参入口

| 模板 | 玩法 | 关键参数（在模板 `<script>` 顶部附近） |
| --- | --- | --- |
| `breakout` 霓虹打砖块 | 反弹清砖、过关加速 | `paddle.speed`、`paddle.w`、`buildBricks` 的行列与 `hp`、`ballSpeed` 公式 |
| `dodger` 星海穿梭 | 无尽闪避 + 收集加分 | 生成间隔 `base`、陨石速度 `vy`、`r` 范围、星屑加分 `25` |
| `snake` 霓虹贪吃蛇 | 经典贪吃蛇 + 加速 | `COLS/ROWS`、初始 `stepMs = 150`、下限 `75`、每 30 分提速 6ms |
| `memory` 水果记忆翻牌 | 4×4 记忆配对 | `SYMBOLS` 水果表、配对翻回延迟 `820`、`data-game-root` + CSS 3D |

### 常见加料（用户想要更丰富时挑 1–2 个就够）

- 粒子/屏幕震动/得分弹字：命中时生成短生命粒子数组，`update` 里衰减、`draw` 里按 alpha 绘制
- 连击倍率：连续得分未失误时倍率 +0.5，失误清零
- 道具：护盾、减速、加长挡板——用简单计时器控制持续时间
- 关卡/波次：每 N 秒或清空砖块后提升一档速度并弹出 `LEVEL X` 提示
- 主题换皮：改 CSS 渐变、配色数组和游戏标题，保持对比度可读

## 校验器会检查什么

`python gamegen.py validate <path>` 静态检查并打印 `PASS/FAIL` 与统计：

- doctype、`lang`、viewport、非空 `<title>`、无未替换的 `{{...}}` 占位符
- 有内联脚本、有 canvas 或 `data-game-root`
- 有键盘/指针/点击输入监听，有动画或定时循环，有重开文案/入口
- 不引用外部或相对资源：`<script src>`、`<link href>`、`@import`、`url(...)` 等
- 提醒网络 API（`fetch`/XHR/WebSocket）与过大文件

## 交付前自检清单

- [ ] `python gamegen.py validate <path>` 输出 `[PASS]`
- [ ] 浏览器打开 `index.html` 真的能玩：开始 → 得分/失败 → 再来一局
- [ ] 键盘和触摸/鼠标都能操作，方向键不会滚动页面
- [ ] 手机宽度 360px 下画面不变形、按钮可点
- [ ] 难度会递增，失败后最高分能保存并重新开始
- [ ] 页面标题、按钮、HUD 都是自然中文且没有残留占位符

## 交付时回复什么

- 游戏路径（或合集入口）与打开方式
- 一句话玩法 + 操作方式（键盘、触屏）
- 列 2–3 个可继续加的方向，例如「加连击倍率 / 换太空主题 / 加双人对战」

## 常用命令

```bash
python gamegen.py list
python gamegen.py new breakout --out my-game --title "我的打砖块"
python gamegen.py new dodger  --out my-game --title "星海穿梭"
python gamegen.py new snake   --out my-game --title "霓虹贪吃蛇"
python gamegen.py new memory  --out my-game --title "水果记忆翻牌"
python gamegen.py gallery --out playable
python gamegen.py validate my-game/index.html
```