<div align="center">

# 🗂️ wiki-keeper

**一个让知识库「自我维护」的 Agent Skill。**

访谈式上手 · 周期性更新车道 · 补偿窗口调度 · 隐私边界优先 · 支持 Claude Code 与 Codex

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-skill-8B5CF6)](https://code.claude.com/docs/en/skills)
[![Codex](https://img.shields.io/badge/Codex-compatible-10a37f)](#快速开始)
[![为 Obsidian / LLM wiki 而生](https://img.shields.io/badge/Obsidian-LLM_wiki-7C3AED)](#它维护什么)
[![欢迎 PR](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) · **简体中文**

</div>

---

## 它解决的问题

第二大脑「易建难守」。

你随手丢进几份资料，搭出一个漂亮的 Obsidian vault，两周后它就开始腐烂：死链、过期的「当前状态」页、
埋在日志里再也不会被人查的事实、想读却一直没读的来源。瓶颈从来不是**采集**，而是**维护**——维护是
重复、枯燥、最该自动跑起来的那类活儿。

大多数「AI 笔记」工具只是给搜索套了个聊天框，回答你**已经写好**的笔记里的问题，却**不会在你睡觉时
保持 vault 的健康**。

> 把分散的经验 → 结构化知识 → 可复用的能力。知识库会像复利一样越用越厚。

<div align="center">
  <img src="docs/images/concept-distill-yourself.jpg" alt="建立知识库，把自己蒸馏出来" width="78%" />
  <br/>
  <sub>「把自己蒸馏出来」——这是 wiki-keeper 服务的整体理念。图中的 claude-obsidian 指生态里负责
  「采集 / 蒸馏」的伴生 vault 工具；wiki-keeper 负责的是其中<strong>持续维护</strong>那一层。</sub>
</div>

## wiki-keeper 是什么

`wiki-keeper` 是一个面向编码 Agent（**Claude Code**、**Codex**）的 **skill**（结构化的提示词 +
参考资料包）。你把它指向一个知识库，然后跟它对话。它会**访谈你**、提出一小组**周期性更新车道
（lanes）**，并留下 Agent 运行这些车道所需的 runbook、状态文件、调度定义——而且能在崩溃、重启、
上下文被压缩之后**恢复**它们。

> 目标**不是**复制某一台机器的自动化，而是访谈**你**、为**你的** vault 选对车道、建立最小可用的
> 周期任务，并留足状态，让任何未来的 Agent 都能安全接手。

它是**被编码成 skill 的方法论**，而不是你得自己托管的重型框架。

## 全局视角

知识库是一个更大循环的中间层：原始来源被蒸馏成结构化 wiki，wiki 再反哺更好的决策与执行。
wiki-keeper 负责的，是在其他一切都在变动时，让这个中间层**保持鲜活、可信赖**。

<div align="center">
  <img src="docs/images/concept-three-layer-workflow.jpg" alt="三层工作流：知识库 + 顶层任务 + 代码执行" width="62%" />
</div>

## 它凭什么不一样

| | wiki-keeper | 普通「AI 笔记」插件 | 裸 cron 任务 |
|---|:---:|:---:|:---:|
| **访谈式**自动上手 | ✅ | ❌ | ❌ |
| **周期性**维护（非一次性） | ✅ | ❌ | ✅ |
| **补偿窗口**（绝不静默跳过漏跑） | ✅ | ❌ | ❌ |
| 写入持久**对象页**，而非只堆日志 | ✅ | ❌ | ❌ |
| **空操作需留证据**（查了哪个窗口、哪些来源） | ✅ | ❌ | ❌ |
| **隐私边界**是一等输入 | ✅ | ⚠️ | ❌ |
| 上下文丢失后可由新 Agent **恢复** | ✅ | ❌ | ⚠️ |
| 按 OS **选对调度器**（任务计划 / launchd / systemd / cron / CI / heartbeat） | ✅ | ❌ | ❌ |
| **检测与执行分离**（不会擅自建日历事件） | ✅ | ⚠️ | ❌ |

## 工作方式

```
        ┌──────────────┐     访谈      ┌─────────────────────┐
  你 ───┤  wiki-keeper ├──────────────▶│     自动化套件      │
        └──────────────┘   5 个问题    │  （你选定的车道）   │
                                       └──────────┬──────────┘
                                                  │ 留下
                         ┌────────────────────────┼────────────────────────┐
                         ▼                         ▼                        ▼
                    runbook              状态文件（游标、              调度定义
                 （怎么跑 +              待办队列、阻塞、            （任务计划、launchd、
                  怎么恢复）             last_success_at）             cron、CI、heartbeat）
```

五个问题就能得到一份可落地的方案：

1. 哪个文件夹 / 工作区是知识库？
2. 自动化只更新 wiki，还是也通知你？
3. 要自动更新什么——聊天、会议、网页文章、工作轨迹、社媒内容、提醒、每日摘要、健康检查、备份？
4. 哪些来源是**禁止**或敏感的？
5. 哪台常开机器 / 运行时来跑这些任务？

然后它会提一个**起步套件**，而不是把你问到崩溃。你确认后，它才动手。

## 它维护什么

wiki-keeper 为 **LLM-wiki 风格的 vault** 而设计——即
[LLM Wiki 模式](https://github.com/karpathy)：用模型从原始来源构建并维护结构化 wiki
（不可变的 `.raw/` 来源 → 生成的 `wiki/` 页 → `index` / `log` / `hot` 入口）。它在 Obsidian vault 上
表现极佳，但控制面概念（补偿窗口、状态文件、对象级写回、健康门）是与 vault 无关的。

## 车道目录

按需选取。每个车道在
[`skills/wiki-keeper/references/task-blueprints.md`](skills/wiki-keeper/references/task-blueprints.md)
里都有完整说明（用途、周期、输入、输出、硬规则）。

| 车道 | 作用 |
|---|---|
| **Wiki 健康检查** | 死链、frontmatter 错误、重复别名、孤儿页、过期索引 |
| **每日简报** | 把近期更新 → 一份简短、面向决策的晨间简报 |
| **夜间反思** | 把当天事实重新接回长期对象页（而非只做摘要） |
| **聊天 / 消息摄取** | 私聊 → 人物 / 项目 / 事件 / 决策 页 |
| **对话历史** | 从你与助手的会话日志里挖掘**你自己的话**，沉淀为可检索记忆 |
| **会议 / 录音摄取** | 转写与纪要 → 项目 / 业务 / 概念 知识 |
| **屏幕活动候选** | 把高信号工作轨迹作为候选浮现（是发现线索，不是事实） |
| **网页 / 官方源监控** | 监控稳定来源，按 URL / 哈希 / 版本去重 |
| **候选深度研究** | 决定哪些候选值得深读 |
| **提醒候选守望** | 基于确认的提醒（候选 → 确认 → 行动） |
| **社媒内容归档 / 回复** | 公私边界严格的「公开安全」内容车道 |
| **运营状态** | 一页看全：哪些车道 fresh / due / stale / blocked / paused |
| **备份 / git 推送** | 保存变更、安全恢复，绝不盲目提交密钥 |

## 快速开始

> 前置：[Claude Code](https://code.claude.com) 或 [Codex](https://openai.com/codex)，以及一个想维护的文件夹。

```bash
git clone https://github.com/jessepwj/wiki-keeper.git
```

**Claude Code** —— 安装 skill 后直接对话：

```bash
cp -r wiki-keeper/skills/wiki-keeper ~/.claude/skills/wiki-keeper
```
```
用 wiki-keeper 给我 ~/notes 这个 vault 配置自动维护。
只更新 wiki，绝不发消息。我的机器是 macOS。
```

**Codex** —— 把 skill 指向你的项目，用默认提示词：

```
Use $wiki-keeper to confirm my vault root, OS/runtime, allowed and forbidden
sources, and notification boundary, then propose a starter bundle.
```

完整步骤见 [`docs/quickstart.md`](docs/quickstart.md)。

## 可运行的示例

[`examples/`](examples/) 里是从一套生产级 Obsidian 自动化系统提炼出的、最小且完全通用的参考实现：

- [`examples/lanes/health_check.py`](examples/lanes/health_check.py) —— 确定性健康检查车道：死链、
  frontmatter 校验、孤儿页检测，带状态推进门。
- [`examples/lanes/operations_status.py`](examples/lanes/operations_status.py) —— 从车道状态文件
  生成 fresh / due / stale / blocked 看板。
- [`examples/schedulers/windows-task-scheduler.ps1`](examples/schedulers/windows-task-scheduler.ps1)
  —— 把车道注册为 Windows 计划任务（模板）。

它们是**用来改的起点**，不是要你依赖的框架。skill 教方法，示例只展示其中一种具体形态。

## 设计原则

这些是承重的核心思想，也是自动化 vault 仍然可信的原因。

- **补偿窗口而非自然日逻辑。** 每个周期任务从 `last_success_at - overlap` 跑到触发时刻。漏跑会被补上，绝不静默跳过。
- **状态只在有证据时推进。** 游标只在「覆盖 + 写回 + 复核 + 健康门 + 运行产物」都完成后才前移。部分失败不推进。
- **空操作是结论，不是耸肩。** 「没有新东西」必须说明查了哪个窗口、哪些来源、回了什么计数。
- **知识活在对象页上。** 人物、项目、来源、概念、事件、风险——不是一堆日期命名的日志。
- **检测 ≠ 执行。** 发现提醒 ≠ 创建日历事件。对外动作需明确确认。
- **隐私是输入，不是补丁。** 禁止来源前置捕获；私有知识绝不泄漏进公开输出。
- **天生可恢复。** runbook + 状态 + 运行产物，让新 Agent 能在重启、崩溃、上下文重置后接手。

## 路线图

- [ ] `examples/` 里补更多通用车道（网页监控、夜间反思）
- [ ] macOS `launchd` 与 Linux `systemd` 调度模板
- [ ] 校验现有自动化套件的 `doctor` 脚本
- [ ] 可选的事件账本工具包（构建 / 校验结构化事件索引）

## 参与贡献

欢迎 PR 与车道蓝图——见 [CONTRIBUTING.md](CONTRIBUTING.md)。尤其欢迎新车道：如果你有一套别人也用得上的
维护流程，把它写成蓝图。

## 前作与致谢

- Andrej Karpathy 的 [LLM Wiki 模式](https://github.com/karpathy)——用 LLM 从原始来源构建并维护结构化
  wiki 的思路。wiki-keeper 是其中**维护层**的独立实现，未复制任何代码或内容。
- 它与 Obsidian + Claude 生态里的任何 LLM-wiki vault 工具天然互补。

## 许可证

[MIT](LICENSE) © Pan Wenjie
