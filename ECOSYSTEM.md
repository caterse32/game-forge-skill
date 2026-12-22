# 游戏开发 AI 插件生态导航

`game-forge-skill` 专注于「把想法变成可直接游玩的单文件 HTML5 小游戏」；如果你要动的是 Unity / Godot / Unreal / Blender 里的工程，或者需要完整的 AI 游戏生产流水线，可以搭配下面这些高热度开源项目使用。

## 已 fork 到本账号的镜像

| 引擎 / 场景 | 你的仓库（fork） | 上游项目 | 用途 |
| --- | --- | --- | --- |
| Unity | [caterse32/Unity-MCP](https://github.com/caterse32/Unity-MCP) | [IvanMurzak/Unity-MCP](https://github.com/IvanMurzak/Unity-MCP) | 用 MCP / Skills / CLI 让 AI 自动开发并测试 Unity 项目，任意 C# 方法可一行暴露成工具 |
| Godot | [caterse32/godot-mcp](https://github.com/caterse32/godot-mcp) | [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp) | 让 AI 启动 Godot 编辑器、运行项目并获取调试输出 |
| Unreal Engine | [caterse32/unreal-mcp](https://github.com/caterse32/unreal-mcp) | [chongdashu/unreal-mcp](https://github.com/chongdashu/unreal-mcp) | 让 Cursor、Claude 等客户端通过自然语言控制 Unreal Engine 5 |

> 这些 fork 是上游仓库的原样副本，代码与版本归上游维护者所有；想跟进更新，在 GitHub 对应仓库点 **Sync fork** 即可。使用前请阅读各自仓库的 LICENSE 与安装说明。

## 更多热门游戏开发插件（官方仓库）

| 方向 | 项目 | 热度 | 用途 |
| --- | --- | --- | --- |
| Unity | [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp) | 约 1.67 万★ | 连接 AI 助手与 Unity 编辑器，管理资源、场景、脚本与自动化任务 |
| Godot | [hi-godot/godot-ai](https://github.com/hi-godot/godot-ai) | 约 4200★ | Godot 编辑器内插件，内置 MCP Server 与 AI 工具，装好即用 |
| Blender | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | 约 3.94 万★ | 通过 Blender 插件让大模型操作 Blender，生成与调整 3D 模型、材质与场景 |
| 全流程 | [nexu-io/opengame](https://github.com/nexu-io/opengame) | 约 7000★ | 面向代码代理的游戏开发 Agent Skills 包，覆盖 Unity / Unreal 及多平台发布 |
| 3D 建模 | [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) | 约 2.95 万★ | 纯 Rust 的轻量 3D 建模引擎，支持 CLI / MCP，可导出 `.glb`、`.stl`、`.obj`、`.blend` 等 |

## 更多热门 AI 代理插件（官方仓库）

| 方向 | 项目 | 热度 | 用途 |
| --- | --- | --- | --- |
| 演示文稿（PPT） | [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) | 约 8.6 万★ | 在任意 AI 代理里把文档或主题生成原生可编辑的 PowerPoint，支持原生形状、图表、表格、公式、动画与旁白，可套用你自己的 `.pptx` 模板 |

## 怎么搭配 game-forge-skill

1. **纯网页小游戏 / game jam 原型**：直接用本仓库的 `gamegen.py new <模板>` 生成单文件 HTML5 游戏，改完就能分享
2. **需要引擎工程**：按上表进入对应引擎的 MCP 仓库，在编辑器里安装插件，再把 MCP Server 配到你的 AI 客户端
3. **需要 3D 资产**：用 Blender / Sculta 生成或调整模型，导出 `.glb` 等格式再导入引擎
4. **从创意到发布**：用 `opengame` 的技能包串联立项、实现与发布；本仓库的四套模板可作为玩法原型和 UI 参考

## 注意事项

- 上述第三方插件均为独立开源项目，与本仓库无隶属或合作关系，许可条款以各自仓库为准
- 引擎插件通常需要本机已安装对应版本的 Unity / Godot / Unreal / Blender
- 给 AI 开放编辑器控制权限前，先读懂对应插件的权限范围，重要工程做好版本备份（git 提交）