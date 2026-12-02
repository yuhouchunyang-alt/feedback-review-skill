# AI 反馈运营 Skill（`feedback-review`）

[![在线交互体验看板](https://img.shields.io/badge/🚀_免下载在线交互体验看板-点击立即试用-2563eb?style=for-the-badge)](https://yuhouchunyang-alt.github.io/feedback-review-skill/report_viewer.html)
[![单元测试](https://img.shields.io/badge/自动化行为测试-14%2F14_通过-16a34a?style=for-the-badge)](feedback-review/tests/test_pipeline.py)
[![零依赖](https://img.shields.io/badge/Python_标准库-零第三方依赖-0f172a?style=for-the-badge)](feedback-review/scripts/feedback_pipeline.py)

> ### 👉 **[点击直接在线体验可视化分诊看板（GitHub Pages · 免下载秒开）](https://yuhouchunyang-alt.github.io/feedback-review-skill/report_viewer.html)**
> 支持点击任意编号展开完整原文核对、查看 AI 分诊理由与现成 FAQ 话术、在线勾选人工复核并导出 `人工复核.json`。

一个面向**产品、运营与客服团队**的可复现用户反馈分析 Agent Skill（VoC 闭环）：将零散用户反馈、工单或社区 Issue 自动整理为**可追溯原始编号的问题清单、FAQ 关联与周报草稿**，并通过零依赖 Python 确定性脚本实现**防遗漏、防伪造引用、防前提冲突、SHA-256 指纹校验**与 **Human-in-the-Loop 人工复核闭环**。

> **开源说明**：本项目为脱敏抽象后的通用开源实现，包含全中文办公助手示例数据集（20 条 / 8 条）以及基于知名开源 AI 平台 **Dify (`langgenius/dify`)** 的 **30 条真实公开 GitHub Issues 实测记录**，不含任何内部业务数据。当前阶段聚焦流程可靠性与核验准确性验证，真实业务提效幅度建议结合团队人工基线实测。

---

## 效果预览（10 秒看懂核心价值）

### 1. 可视化核验与人工复核看板（内置 `report_viewer.html`，支持导入任意批次并一键导出 `人工复核.json`）
![可视化核验看板预览](assets/report_preview.png)

### 2. 确定性核验拦截与 14 项自动化测试（防幻觉 / 防漏项 / 防前提冲突）
![核验拦截预览](assets/guardrail_error_preview.png)

---

## 1. 已完成的验证与运行结果

| 验证项 | 已完成结果 |
|---|---|
| 真实公开数据实测 | **Dify (`langgenius/dify`) 30 条真实公开 GitHub Issues**，归并为 11 组，原始编号 100% 覆盖、原文引用全通过 |
| 合成数据批次 1 | 20 条合成反馈，整理为 11 组，覆盖 6 类主分类与 FAQ 条件匹配 |
| 合成数据批次 2 | 8 条新合成反馈，整理为 6 组，验证跨批次泛化复用 |
| 自动确定性核验 | 编号完整性、重复归组、原文连续引用、已知归并前提、FAQ 适用条件及频次自动计算 |
| 自动化行为测试 | **14 项单元测试全部通过**（覆盖错误输入、漏项、误合并、伪造引用、旧指纹与复核状态） |
| 故障拦截演示 | 故意删掉 `F020` 时被拦截；混合“缺负责人”与“遗漏负责人”时被拦截（退出码 2，拒绝交付） |
| 人工复核闭环 | 初始全部保留 `pending`，复核决定独立保存在 `人工复核.json` 并绑定分析指纹 |

**直接查看产出文件：**
- [真实公开数据实测：Dify 30 条问题清单](运行记录/真实公开数据30条结果/问题清单.md) ｜ [Dify 30 条周报草稿](运行记录/真实公开数据30条结果/反馈周报.md)
- [合成数据第一批：问题清单](运行记录/首次20条结果/问题清单.md) ｜ [第一批周报](运行记录/首次20条结果/反馈周报.md)
- [合成数据第二批：问题清单](运行记录/第二批8条结果/问题清单.md)
- [实际故障拦截演示记录](运行记录/故障演示/故障演示.md)
- [Skill 入口文件](feedback-review/SKILL.md)

---

## 2. 项目解决什么业务痛点？

在处理用户反馈、客服工单或社区 Issue 时，常见 4 个痛点：
1. **大模型直接写周报不可信**：容易漏掉原始反馈、算错频次，或编造原文里没有的细节。
2. **相似表象下前提不同**：例如“源文没写负责人”属于使用指引，而“源文写了负责人但模型漏提取”属于输出质量缺陷，不能混为一谈。
3. **FAQ 乱匹配**：缺少适用条件强校验时，AI 容易把有前置限制的 FAQ 套用到不满足条件的用户身上。
4. **缺少人工复核审计链路**：分析改了、旧复核却没失效，难以形成可追溯的运营闭环。

---

## 3. 系统架构：语义判断与确定性核验解耦

```mermaid
flowchart TD
    A[原始反馈 + 业务规则/FAQ] --> B[Python脚本 prepare: 输入校验与SHA-256指纹锁定]
    B --> C[AI Agent: 语义分类、问题归并、原文引用、FAQ匹配]
    C --> D[Python脚本 finish: 覆盖完整性/原文引用/前提冲突/FAQ条件核验]
    D -->|核验不通过 Exit 2| C
    D -->|核验通过| E[问题清单.md / 反馈周报.md / 结构化JSON / 核验报告]
    E --> F[人工逐组复核 pending -> confirmed / needs_edit]
    F --> G[绑定指纹回填复核状态，生成新一轮结果]
```

**核心设计原则**：AI 只做它擅长的语义理解与归因，**所有计数、来源覆盖、原文引用校验、前提冲突拦截与指纹防篡改全部交给零依赖 Python 标准库脚本**。

---

## 4. 快速启动（零第三方依赖，Python 3.10+）

### 方式一：双击打开可视化看板 / Windows 一键演示
- **可视化看板**：直接用浏览器双击打开根目录的 [report_viewer.html](report_viewer.html)，即可交互浏览 Dify 30 条实测结果、导入任意新批次 `结果数据.json`，并在界面上逐组勾选复核状态后一键导出 `人工复核.json`。
- **一键运行演示**：双击项目根目录的 [启动示例.cmd](启动示例.cmd)（或运行 `.\run_demo.ps1`），脚本会自动调用系统 `python` 重新核验演示数据并打开新生成的结果目录。

### 方式二：命令行完整跑通新反馈

```powershell
# 1. 准备任务包（检查输入合法性并生成输入指纹）
python -X utf8 .\feedback-review\scripts\feedback_pipeline.py prepare `
  --input .\feedback-review\examples\feedback_new.json `
  --out .\runs\new-input-01

# 2. 将生成的 task_bundle.json 与 AI任务说明.md 交给任意支持 Skill 的 AI Agent，输出 analysis.json

# 3. 核验 AI 分析并生成报告（核验失败返回退出码 2，不会生成残缺结果）
python -X utf8 .\feedback-review\scripts\feedback_pipeline.py finish `
  --bundle .\runs\new-input-01\task_bundle.json `
  --analysis .\runs\analysis.json `
  --out .\runs\new-result-01
```

### 方式三：运行 14 项自动化行为测试

```powershell
python -X utf8 .\feedback-review\tests\test_pipeline.py
```

---

## 5. 如何安装到你的 AI Agent（支持主流国内外 Agent）

本项目遵循通用 **Agent Skills 规范**（`SKILL.md` + 零依赖 Python 标准库脚本），不绑定特定大模型或私有 API。

- **已实测通过**：Codex、Antigravity（14 项单元测试与 Dify 30 条真实公开数据链路均已跑通）。
- **兼容生态（按同一规范接入）**：任何支持读取本地文件与运行终端命令的 Agent（如 **Claude Code、Cursor、WorkBuddy、搭子 DuMate、Trae**，以及接入 **DeepSeek-V3 / R1 API** 的 Agent）。

### 安装方式（二选一）

| 方式 | 操作方法 |
|---|---|
| **方式 A：安装为本地 Skill** | 将 `feedback-review/` 文件夹复制到你的 Agent 技能目录：<br>• **Antigravity**：`~/.gemini/config/skills/` 或项目 `.agents/skills/`<br>• **Codex**：`~/.codex/skills/` 或项目 `.agents/skills/`<br>• **Claude Code**：`~/.claude/skills/` 或项目 `.claude/skills/`<br>• **WorkBuddy / Trae / Cursor**：直接放入工作区根目录或对应的自定义 Skills 目录 |
| **方式 B：零安装直接调用** | 无需配置目录，直接把 [feedback-review/SKILL.md](feedback-review/SKILL.md) 路径发给你的 AI 并粘贴下方口令 |

### 可直接复制的触发口令

> 请读取 `feedback-review/SKILL.md`，按其中流程处理我提供的新反馈：先保留原始编号、原话和补充信息整理任务包，再根据规则生成本轮 `analysis.json`，最后运行 `finish` 核验脚本交付问题清单、周报和人工复核表（人工状态默认保留 `pending`）。

---

## 6. 关键核验机制一览

| 核验维度 | 拦截逻辑 | 典型拦截报错 |
|---|---|---|
| 来源完整性 | 原始编号必须 100% 覆盖且仅归属一个主问题组 | `来源覆盖不完整，缺少：F020` |
| 前提一致性 | 同组内 `scenario` 与 `policy.json` 定义的关键事实前提必须一致 | `G002归并前提冲突或缺失不一致：owner_in_source` |
| 原文防幻觉 | 每条证据 `quote` 必须是对应原始记录 `text` 或 `context` 的连续子串 | `G001引用不在原话或补充信息中` |
| FAQ 条件强校验 | 仅允许引用知识库中已存在的 FAQ，且组内每条记录均须满足 `conditions` | `G001的FAQ不适用于F001：file_over_limit` |
| 指纹防串用 | 输入/知识/策略绑定 `input_digest`，人工复核绑定 `analysis_digest` | `AI分析已变化，请重新人工复核` |
| 原子写入保护 | 使用临时目录原子重命名，拒绝覆盖已有输出目录 | `输出目录已存在，请换一个新目录` |

---

## 7. 人工复核闭环（Human-in-the-Loop）

每次生成的结果目录包含 5 个文件：`问题清单.md`、`反馈周报.md`、`结果数据.json`、`核验报告.json`、`人工复核.json`。

复核人只需编辑 `人工复核.json` 中的 `reviewer` 与各组 `decision`（`pending` / `confirmed` / `needs_edit`，选择 `needs_edit` 时必须填写修改原因 `note`），再用 `--review` 参数重新生成报告：

```powershell
python -X utf8 .\feedback-review\scripts\feedback_pipeline.py finish `
  --bundle .\runs\new-input-01\task_bundle.json `
  --analysis .\runs\analysis.json `
  --review .\runs\my-review.json `
  --out .\runs\reviewed-result-01
```

---

## 8. 项目目录结构

```text
feedback-review-skill/
├─ README.md                          项目说明与效果预览
├─ report_viewer.html                 零依赖单页可视化核验与人工复核看板（双击即用）
├─ .gitignore                         Git 忽略配置（忽略 runs/ 与缓存）
├─ 启动示例.cmd                        Windows 双击演示入口
├─ run_demo.ps1                       自动调用系统 Python 运行演示
├─ assets/
│  ├─ report_preview.png              Dify 30 条真实公开数据报告预览图
│  └─ guardrail_error_preview.png     故障拦截与 14 项测试运行截图
├─ feedback-review/
│  ├─ SKILL.md                        AI Agent Skill 入口规范
│  ├─ agents/openai.yaml              技能元数据与默认调用提示
│  ├─ scripts/feedback_pipeline.py    零依赖准备、确定性核验与报告生成脚本
│  ├─ references/
│  │  ├─ rules.md                     分类、归并与复核规则
│  │  ├─ analysis-schema.md           输入与输出 JSON Schema 说明
│  │  └─ policy.json                  主分类、跟进角色与归并前提配置
│  ├─ examples/                       合成测试集 + Dify 30 条真实公开数据样例
│  └─ tests/test_pipeline.py          14 项自动化行为测试
└─ 运行记录/
   ├─ 真实公开数据30条输入/            Dify 30 条公开 Issue 任务包
   ├─ 真实公开数据30条结果/            Dify 30 条实测产出与核验报告
   ├─ 首次20条输入/ & 首次20条结果/    合成数据批次 1
   ├─ 第二批8条输入/ & 第二批8条结果/  合成数据批次 2
   └─ 故障演示/                        漏项与前提冲突拦截样例
```

---

## 9. 常见设计问答

- **为什么不直接让大模型一口气生成周报？**
  直接生成的周报无法保证不漏项、不重复计数、不编造原文引用。把 AI 语义判断与脚本确定性核验解耦后，每条结论都能追溯回原始编号，任何结构或前提违约都会被脚本硬拦截。
- **自动核验通过是否等于 100% 分类正确？**
  不是。脚本验证的是结构完整性、原文存在性和显式约束；语义归类是否合理、业务优先级如何排期仍由运营/产品在 `人工复核.json` 中最终确认。
- **如何接入真实业务？**
  将 `examples/knowledge_demo.json` 替换为团队确认的真实规则与 FAQ，调整 `references/policy.json` 的分类与归并前提字段，先用小批量真实反馈试跑并完成人工复核即可上线。
