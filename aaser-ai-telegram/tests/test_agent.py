import pytest

from app.agent import Agent, safe_calculate


def test_safe_calculator_arithmetic():
    assert safe_calculate("(12 + 8) * 3 / 2") == "30.0"


@pytest.mark.parametrize("expression", [
    "__import__('os').system('echo unsafe')",
    "open('/tmp/file', 'w')",
    "2 ** 99",
    "x + 1",
])
def test_safe_calculator_rejects_unsafe_input(expression):
    with pytest.raises((ValueError, TypeError)):
        safe_calculate(expression)


class FakeStore:
    def search(self, user_id, query, limit=5):
        return [{"role": "user", "content": "معلومة سابقة"}]


class FakeClient:
    def __init__(self):
        self.calls = 0

    async def complete(self, model, messages, tools=None):
        self.calls += 1
        if self.calls == 1:
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "id": "call-1",
                    "type": "function",
                    "function": {"name": "calculator", "arguments": '{"expression":"7*8"}'},
                }],
            }
        assert messages[-1]["role"] == "tool"
        assert '"56"' in messages[-1]["content"]
        return {"role": "assistant", "content": "الناتج 56"}


@pytest.mark.asyncio
async def test_agent_executes_tool_then_returns_answer():
    agent = Agent(FakeClient(), FakeStore())
    result = await agent.run("openrouter/free", [{"role": "user", "content": "7*8"}], 123)
    assert result == "الناتج 56"
