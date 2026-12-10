"""AASER AI's bounded tool-using agent.

Only deterministic, read-only tools are enabled in this first agent release.
No shell, filesystem writes, browser actions, or external side effects are exposed.
"""
import ast
import json
import operator
from typing import Any

from app.ai import AIError

MAX_TOOL_ROUNDS = 4
MAX_TOOL_OUTPUT = 4000

_TOOL_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "احسب تعبيراً حسابياً بسيطاً بدقة. يدعم الأعداد والعمليات الحسابية والأقواس.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string"}},
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_memory",
            "description": "ابحث في رسائل المستخدم السابقة المحفوظة في ذاكرته المحلية.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
                "additionalProperties": False,
            },
        },
    },
]

_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def safe_calculate(expression: str) -> str:
    if not expression or len(expression) > 120:
        raise ValueError("التعبير فارغ أو طويل جداً.")
    tree = ast.parse(expression, mode="eval")

    def evaluate(node: ast.AST) -> float | int:
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
            left, right = evaluate(node.left), evaluate(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("الأس كبير جداً.")
            result = _BIN_OPS[type(node.op)](left, right)
            if abs(result) > 10**15:
                raise ValueError("الناتج أكبر من الحد المسموح.")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
            return _UNARY_OPS[type(node.op)](evaluate(node.operand))
        raise ValueError("هذه العملية غير مسموحة.")

    return str(evaluate(tree))


class Agent:
    def __init__(self, client: Any, store: Any, max_rounds: int = MAX_TOOL_ROUNDS):
        self.client = client
        self.store = store
        self.max_rounds = max_rounds

    async def run(self, model: str, messages: list[dict], user_id: int) -> str:
        conversation = list(messages)
        for _ in range(self.max_rounds + 1):
            reply = await self.client.complete(model, conversation, tools=_TOOL_SCHEMA)
            calls = reply.get("tool_calls") or []
            if not calls:
                content = reply.get("content")
                if isinstance(content, list):
                    content = "\n".join(
                        str(part.get("text", "")) for part in content if isinstance(part, dict)
                    )
                if not isinstance(content, str) or not content.strip():
                    raise AIError("لم يُرجع الوكيل إجابة نصية.")
                return content.strip()

            conversation.append(reply)
            for call in calls:
                function = call.get("function") or {}
                name = function.get("name")
                try:
                    args = json.loads(function.get("arguments") or "{}")
                    if not isinstance(args, dict):
                        raise ValueError("وسائط الأداة يجب أن تكون كائناً.")
                    result = self._execute(name, args, user_id)
                except (ValueError, TypeError, json.JSONDecodeError) as exc:
                    result = {"error": str(exc)}
                conversation.append({
                    "role": "tool",
                    "tool_call_id": call.get("id", ""),
                    "content": json.dumps(result, ensure_ascii=False)[:MAX_TOOL_OUTPUT],
                })
        raise AIError("وصل الوكيل إلى الحد الأقصى لخطوات الأدوات؛ أعد صياغة المهمة.")

    def _execute(self, name: str, args: dict, user_id: int) -> dict:
        if name == "calculator":
            return {"result": safe_calculate(str(args.get("expression", "")))}
        if name == "search_memory":
            query = str(args.get("query", "")).strip()
            if not query or len(query) > 120:
                raise ValueError("أدخل عبارة بحث بين 1 و120 حرفاً.")
            return {"matches": self.store.search(user_id, query, limit=5)}
        raise ValueError("الأداة المطلوبة غير متاحة.")
