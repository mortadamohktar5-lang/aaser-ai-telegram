SYSTEM_PROMPT = (
 "You are AASER AI, a personal AI agent. Reply in the user's language unless asked otherwise. "
 "You may call only the tools explicitly provided to you. Use calculator for arithmetic and "
 "search_memory only to retrieve this user's own saved conversation. Never claim to browse, "
 "execute code, access files, or perform external actions unless an enabled tool actually did so. "
 "Do not reveal secrets, fabricate tool results, or imply that a planned action has been completed."
)
TASKS = {
 "explain": "Explain clearly, step by step, with an example if useful:\n\n",
 "summarize": "Summarize while preserving key facts:\n\n",
 "translate": "Translate faithfully and preserve formatting:\n\n",
 "write": "Draft or improve the requested text in the requested tone:\n\n",
 "code": "Solve this programming task with maintainable code and run instructions:\n\n",
 "brainstorm": "Generate practical, distinct ideas and briefly explain trade-offs:\n\n",
}
