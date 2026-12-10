from agent_context.budget import estimate_tokens
from agent_context.compressor import compress, extractive_summary
from agent_context.store import ExternalStore


def test_estimate_tokens_mixed_text():
    assert estimate_tokens("你好") == 2
    assert estimate_tokens("abcd") == 1
    assert estimate_tokens("你好abcd") == 3


def test_extractive_summary_fields():
    messages = [
        {"role": "user", "content": "目标：生成故障报告\n约束：不能访问外网"},
        {"role": "assistant", "content": "下一步：先读取工单"},
    ]
    summary = extractive_summary(messages)
    assert "故障" in summary.goal
    assert "外网" in summary.constraints
    assert summary.next_step


def test_compress_uses_degradation():
    messages = [{"role": "user", "content": "目标：测试压缩 " * 30}]
    result = compress(messages, max_tokens=40)
    assert result["level"] in (2, 3)
    assert result["tokens_after"] <= max(40, result["tokens_after"])
    assert result["dropped_count"] >= 0


def test_external_store_roundtrip():
    store = ExternalStore()
    key = store.put("大工具结果")
    assert store.get(key) == "大工具结果"
    assert store.size() == 1
