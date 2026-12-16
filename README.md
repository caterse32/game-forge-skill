# game-forge-skill

**给 AI 编程代理用的游戏生成插件（Agent Skill）**：一句话生成可直接游玩的单文件 HTML5 小游戏。内置 4 套经过打磨的原生模板（打砖块、无尽闪避、贪吃蛇、记忆翻牌）和一个零依赖的生成/校验 CLI——不用构建、不依赖 CDN，双击 HTML 就能玩。

> 方向参考：AI 游戏生成与 Agent Skills 是当前 GitHub 上的高热度赛道（例如 `nexu-io/opengame` 约 7000★，Unity / Godot / Blender 系的 MCP 插件多在数千到数万★）。本项目是独立原创实现，与上述项目无关联。

## 特性

- **4 套完整模板**：全部是原创单文件 HTML+CSS+JS，无外部资源、可离线，带开始/结束界面、计分、最高分、难度递进和粒子特效等完整手感设计
- **游戏生成 CLI `gamegen.py`**：`list` 看模板、`new` 换标题一键生成、`gallery` 生成可浏览合集、`validate` 静态质量校验
- **零第三方依赖**：Python 3.9+ 标准库即可运行
- **`SKILL.md` 技能说明**：把玩法设计、代码骨架、调参入口、加料清单和验收标准写清楚，直接放进 Agent 的 skills 目录即可读取
- **支持键盘 + 鼠标 + 触屏**：手机宽度下自适应，方向键不会滚动页面
- **可验证**：自带 18 项单元测试；生成物可用校验器离线检查

## 内置模板

| 模板 id | 名称 | 类型 | 操作 | 看点 |
| --- | --- | --- | --- | --- |
| `breakout` | 霓虹打砖块 | 街机 / 反应 | ← → / A D、鼠标、手指；点击或空格发球 | 砖块分耐久、过关加行加速、粒子爆裂 |
| `dodger` | 星海穿梭 | 无尽闪避 | 方向键 / WASD、鼠标、拖动 | 时间越久陨石越快越密，收集星屑加分 |
| `snake` | 霓虹贪吃蛇 | 经典 / 反应 | 方向键 / WASD、滑动、屏幕方向键 | 吃果实加速、空格暂停、倒计时平滑步进 |
| `memory` | 水果记忆翻牌 | 记忆 / 休闲 | 点击、轻触、Tab + 回车 | 纯 DOM + CSS 3D 翻牌，计步计时、最佳步数记录 |

所有游戏都支持：开始界面、重新开始、`localStorage` 最高分（隐私模式下自动降级不报错）、移动端 viewport 适配。

## 快速开始

```bash
# 1. 看看有哪些模板
python gamegen.py list

# 2. 生成一个游戏（标题可自定义）
python gamegen.py new breakout --out my-game --title "我的打砖块"

# 3. 打开 my-game/index.html 即可游玩；或起个本地静态服务
python -m http.server 8000 --directory my-game

# 4. 一次生成包含全部模板的合集页
python gamegen.py gallery --out playable
```

`new` 和 `gallery` 默认不会覆盖已有文件，需要覆盖时加 `--force`。

## 作为 AI 代理插件使用

把整个仓库（或仓库目录的副本）放到你的 Agent 技能目录中，例如 Claude Code 风格：

```bash
cp -r game-forge-skill ~/.claude/skills/game-forge
```

之后代理会自动加载 `SKILL.md` 中的工作流；也可以直接在对话里说：

- 「用 `game-forge` 生成一个霓虹风格的打砖块小游戏」
- 「用 `game-forge` 做一个太空主题的躲避游戏，带护盾道具」
- 「照 `game-forge` 的记忆翻牌模板做一个动物主题版」

`SKILL.md` 里写明了从零生成时的单文件约束、推荐状态机骨架、四套模板的调参入口、加料清单和交付前自检清单。

## CLI 参考

```text
python gamegen.py list                                      列出模板
python gamegen.py new <template> --out DIR [--title T] [--force]   生成单个游戏
python gamegen.py gallery --out DIR [--force]               生成合集（4 个游戏 + 入口页）
python gamegen.py validate PATH [PATH ...] [--json]         校验一个或多个 HTML
python gamegen.py --version                                 显示版本
```

`new` 与 `gallery` 写完文件后会自动校验并打印报告；校验失败时进程返回非零退出码，方便接入脚本或 CI。

## `validate` 检查规则

- 文件存在、UTF-8 可读；有 `<!doctype html>`、`<html lang="…">`、viewport meta
- `<title>` 非空，且没有任何未替换的 `{{...}}` 占位符
- 至少一段内联 `<script>`；存在 `<canvas>` 或 `data-game-root`
- 存在键盘 / 指针 / 点击输入监听
- 存在 `requestAnimationFrame` / `setTimeout` / `setInterval` 循环
- 存在「再来一局 / 重新开始」等重开入口文案
- **单文件约束**：拒绝外部或相对的 `<script src>`、`<img src>`、`<link href>`、`@import`、CSS `url(...)`；允许 `data:` URI
- 提示项：使用 `fetch` / `XMLHttpRequest` / `WebSocket`、文件超过 200 KB、扩展名不是 `.html`

## 项目结构

```text
game-forge-skill/
├── SKILL.md              # 给 AI 代理的游戏生成技能说明
├── gamegen.py            # 生成 + 校验 CLI（零依赖）
├── templates/
│   ├── breakout.html     # 霓虹打砖块
│   ├── dodger.html       # 星海穿梭
│   ├── snake.html        # 霓虹贪吃蛇
│   └── memory.html       # 水果记忆翻牌
├── tests/test_gamegen.py # 单元测试与 CLI 测试
├── ECOSYSTEM.md          # 游戏开发 AI 插件生态导航
├── LICENSE
└── README.md
```

模板中的 `{{TITLE}}` 是标题占位符，由 `new` / `gallery` 在生成时替换；直接打开 `templates/` 下的原始文件时标题处会显示占位符，这是预期行为。

## 添加自己的模板

1. 在 `templates/` 下新建 `mygame.html`，遵循 `SKILL.md` 的硬性规则，用 `{{TITLE}}` 标记标题位置
2. 在 `gamegen.py` 的 `TEMPLATES` 字典里登记一条（id、标题、图标、一句话简介、标签、文件名）
3. 运行 `python gamegen.py new mygame --out /tmp/demo`，确认输出 `[PASS]`
4. 浏览器实测：开始 → 得分/失败 → 再来一局

## 测试

```bash
python -m unittest discover -s tests -v
```

测试覆盖：模板注册、渲染与标题转义、生成/覆盖保护、合集生成、校验器正反用例、CLI 退出码与 JSON 输出。四套模板的内联脚本也通过 Node 语法检查与无头 Chromium 实际试玩验证。

## 游戏开发生态

引擎内开发（Unity / Godot / Unreal / Blender）与 3D 建模的热门 AI 插件清单、账号下的 fork 镜像及搭配方式见 [`ECOSYSTEM.md`](ECOSYSTEM.md)。

## License

MIT