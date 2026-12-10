# agent-context-kit

**一个原创的 Agent 上下文预算与三级降级工具包**：结构化摘要、Token 预算估算、外置大工具结果。

> 用途：展示"长会话超窗"问题的工程解法。不调用任何 LLM，全部为确定性启发式实现，便于测试和讲解。源码完全原创。

![流程](assets/flow.svg)

## 问题背景

Agent 长会话会遇到三个问题：

1. 工具返回的大 JSON 占满上下文窗口；
2. 早期对话细节挤占当前任务所需空间；
3. 自由文本摘要会丢关键信息且不可校验。

本工具包给出一条可解释的降级链：

```text
全量消息 → 预算检查 → L1 结构化摘要 + 最近消息 → L2 摘要 + 最后一条用户消息 → L3 仅摘要
```

## 核心能力

- `estimate_tokens`：中英文混合的 Token 粗估（CJK 按 1 字 1 token，ASCII 按 4 字符 1 token）
- `StructuredSummary`：9 字段结构化摘要，可转 Prompt
- `compress`：按预算自动选择降级级别，返回压缩前后 token 数
- `ExternalStore`：把大工具结果外置为 `cache_id`，需要时再取回
- 4 个单元测试，覆盖预算、降级、外置存取

## 快速开始

```python
from agent_context.compressor import compress
from agent_context.budget import total_tokens

messages = [
    {"role": "user", "content": "目标：整理本周故障报告"},
    {"role": "assistant", "content": "已读取工单列表"},
    {"role": "tool", "content": "..." * 500},
]

result = compress(messages, max_tokens=120)
print(result["level"], result["tokens_before"], result["tokens_after"])
print(result["summary"].to_prompt())
```

## 九个摘要字段

`goal / constraints / decisions / completed / pending / entities / risks / open_questions / next_step`

结构化理由：自由摘要不可校验；结构化字段可以做非空检查、与上轮对比、按字段注入 Prompt。

## 文档索引

- [设计说明](docs/DESIGN.md)
- [面试讲解要点](docs/INTERVIEW_NOTES.md)
- [变更记录](CHANGELOG.md)

## 已知限制

- Token 估算是启发式，不替代 tiktoken 等精确分词器。
- 摘要是抽取式，不调用 LLM，所以不会"生成"原文没有的信息——这是优点也是上限。
- `ExternalStore` 是内存实现；生产应接 Redis 或对象存储并加 TTL。

## License

MIT © yjq
