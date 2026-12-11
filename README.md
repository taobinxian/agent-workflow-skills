# agent-workflow-skills

多 Agent 协作派发、Git/MR 交付与 OpenSpec TDD 落地工作流 Agent Skill 合集（适配 Antigravity / Claude Code / Codex / Cursor）。

## 包含技能

| Skill | 定位 |
| :--- | :--- |
| `codex-acp-dispatch` | 通过 ACP / `acpx` 向本地 OpenAI Codex 派发编码、评审与多轮任务并同步线程 |
| `opsx-apply-disciplined` | OpenSpec 变更的 TDD 纪律化落地（RED → GREEN → 全量验收） |
| `mr-only-skill` | 提交代码 → 创建 MR/PR → 评审合并标准流 |
| `mr-make-up-skill` | 提交代码 → 创建/合并 MR → `make up` 本地容器部署流 |
| `mr-deploy-skill` | 提交代码 → 创建/合并 MR → `make deploy` 服务发布流 |
| `geo-best-practices` | 面向 ChatGPT Search / Perplexity / Claude / Gemini 的 GEO 诊断与落地流（含零依赖 `geo_audit.py`） |

> 注：本合集为脱敏通用版，不内置任何私密 Token 或特定代码仓库硬编码信息。搭配 [`devrecap`](https://github.com/taobinxian/devrecap) 与 [`eval-prompt-loop`](https://github.com/taobinxian/eval-prompt-loop) 可覆盖完整个人研发闭环。

## 安装

```bash
chmod +x install.sh && ./install.sh
```
