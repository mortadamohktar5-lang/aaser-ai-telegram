import httpx

class AIError(RuntimeError):
    pass

class OpenRouterClient:
    def __init__(self, key: str, base_url: str, allowed_models: tuple[str, ...]):
        self.key, self.base_url, self.allowed_models = key, base_url, allowed_models

    def _validate_model(self, model: str) -> None:
        if model not in self.allowed_models:
            raise AIError("النموذج غير موجود في قائمة النماذج المجانية المسموح بها.")
        if model != "openrouter/free" and not model.endswith(":free"):
            raise AIError("تم رفض النموذج: لا يحمل معرّفاً مجانياً صريحاً.")

    async def complete(self, model: str, messages: list[dict], tools: list[dict] | None = None) -> dict:
        self._validate_model(model)
        payload = {"model": model, "messages": messages, "temperature": 0.4}
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"
        try:
            async with httpx.AsyncClient(timeout=75) as client:
                response = await client.post(
                    self.base_url + "/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.key}",
                        "Content-Type": "application/json",
                        "X-Title": "AASER AI",
                    },
                    json=payload,
                )
            if response.status_code >= 400:
                detail = ""
                try:
                    detail = response.json().get("error", {}).get("message", "")
                except Exception:
                    pass
                raise AIError(f"تعذر تنفيذ الطلب بالنموذج المجاني (HTTP {response.status_code}). {detail[:200]}")
            message = response.json()["choices"][0]["message"]
            if not isinstance(message, dict):
                raise AIError("وصل رد غير متوقع من مزود الذكاء الاصطناعي.")
            return message
        except httpx.TimeoutException as e:
            raise AIError("انتهت مهلة الاتصال بالنموذج المجاني.") from e
        except httpx.HTTPError as e:
            raise AIError("تعذر الاتصال بخدمة الذكاء الاصطناعي.") from e
        except (KeyError, IndexError, TypeError, ValueError) as e:
            raise AIError("وصل رد غير متوقع من مزود الذكاء الاصطناعي.") from e

    async def chat(self, model: str, messages: list[dict]) -> str:
        message = await self.complete(model, messages)
        answer = message.get("content", "")
        if isinstance(answer, list):
            answer = "\n".join(str(x.get("text", "")) for x in answer if isinstance(x, dict))
        if not answer or not str(answer).strip():
            raise AIError("أعاد النموذج إجابة فارغة.")
        return str(answer).strip()
