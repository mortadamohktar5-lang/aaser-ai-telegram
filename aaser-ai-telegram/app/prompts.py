SYSTEM_PROMPT = (
    "You are AASER AI, a helpful multilingual assistant. Reply in the user's language "
    "unless asked otherwise. Be accurate and honest. Never claim to browse, execute code, "
    "or access files unless a tool actually did so."
)
TASKS = {
    "explain": "Explain clearly, step by step, with an example if useful:\\n\\n",
    "summarize": "Summarize while preserving key facts:\\n\\n",
    "translate": "Translate faithfully and preserve formatting:\\n\\n",
    "write": "Draft or improve the requested text in the requested tone:\\n\\n",
    "code": "Solve this programming task with maintainable code and run instructions:\\n\\n",
    "brainstorm": "Generate practical, distinct ideas and briefly explain trade-offs:\\n\\n",
}
