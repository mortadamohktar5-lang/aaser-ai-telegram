import asyncio,logging,time
from collections import defaultdict,deque
from aiogram import Bot,Dispatcher,F
from aiogram.filters import Command,CommandStart
from aiogram.types import Message
from aiogram.enums import ChatAction
from app.config import load_settings,validate_runtime
from app.db import ChatStore
from app.ai import OpenRouterClient,AIError
from app.agent import Agent
from app.prompts import SYSTEM_PROMPT,TASKS
logging.basicConfig(level=logging.INFO)
log=logging.getLogger("aaser-ai")
cfg=load_settings()
validate_runtime(cfg)
store=ChatStore(cfg.db_path)
client=OpenRouterClient(cfg.openrouter_api_key,cfg.base_url,cfg.free_models)
agent=Agent(client,store)
dp=Dispatcher()
selected_models={}
request_log=defaultdict(deque)
def rate_ok(uid):
 now=time.monotonic(); q=request_log[uid]
 while q and now-q[0]>60: q.popleft()
 if len(q)>=cfg.requests_per_minute: return False
 q.append(now); return True
async def send_text(message,text):
 for i in range(0,len(text),3900): await message.answer(text[i:i+3900])
async def answer_prompt(message,prompt):
 uid=message.from_user.id
 if len(prompt)>cfg.max_message_chars:
  await message.answer(f"الرسالة طويلة. الحد {cfg.max_message_chars} حرف."); return
 if not rate_ok(uid):
  await message.answer("تجاوزت الحد المؤقت للطلبات. انتظر دقيقة."); return
 history=store.history(uid,cfg.max_history_messages)
 store.add(uid,"user",prompt)
 model=selected_models.get(uid,cfg.default_model)
 msgs=[{"role":"system","content":SYSTEM_PROMPT},*history,{"role":"user","content":prompt}]
 await message.bot.send_chat_action(message.chat.id,ChatAction.TYPING)
 try:
  result=await agent.run(model,msgs,uid)
  store.add(uid,"assistant",result)
  await send_text(message,result)
 except AIError as e: await message.answer(f"تعذر تنفيذ الطلب: {e}")
 except Exception:
  log.exception("Unhandled bot error")
  await message.answer("حدث خطأ غير متوقع. لم يتم التحويل إلى نموذج مدفوع.")
@dp.message(CommandStart())
async def start(message):
 await message.answer(f"مرحباً بك في {cfg.bot_name} 🤖\nأنا وكيلك الذكي. أستطيع الحساب والبحث في ذاكرتك المحلية.\nاكتب /help للمساعدة.")
@dp.message(Command("help"))
async def help_cmd(message):
 await message.answer("الأوامر:\n/new — محادثة جديدة\n/models — النماذج المجانية المسموحة\n/model MODEL_ID — اختيار نموذج\n/task explain|summarize|translate|write|code|brainstorm نصك\n/help — المساعدة")
@dp.message(Command("new"))
async def new_cmd(message):
 store.clear(message.from_user.id); await message.answer("بدأت محادثة جديدة، ومُسح سجل محادثاتك.")
@dp.message(Command("models"))
async def models_cmd(message):
 await message.answer("النماذج المسموحة:\n"+"\n".join("• "+x for x in cfg.free_models)+"\nلا يوجد تحويل تلقائي إلى نموذج مدفوع.")
@dp.message(Command("model"))
async def model_cmd(message):
 parts=(message.text or "").split(maxsplit=1)
 if len(parts)==1:
  await message.answer("النموذج الحالي: "+selected_models.get(message.from_user.id,cfg.default_model)); return
 name=parts[1].strip()
 if name not in cfg.free_models:
  await message.answer("هذا النموذج غير مسموح. استخدم /models."); return
 selected_models[message.from_user.id]=name
 await message.answer("تم اختيار "+name)
@dp.message(Command("task"))
async def task_cmd(message):
 parts=(message.text or "").split(maxsplit=1)
 if len(parts)<2: await message.answer("مثال: /task summarize اكتب النص هنا"); return
 args=parts[1].split(maxsplit=1)
 if args[0].lower() not in TASKS or len(args)<2:
  await message.answer("المهام: "+", ".join(TASKS)+"\nأضف نص المهمة بعد اسمها."); return
 await answer_prompt(message,TASKS[args[0].lower()]+args[1])
@dp.message(F.text)
async def text_cmd(message): await answer_prompt(message,message.text or "")
async def main():
 bot=Bot(cfg.bot_token)
 try:
  me=await bot.get_me(); log.info("Running as @%s",me.username)
  await dp.start_polling(bot)
 finally: await bot.session.close()
if __name__=="__main__": asyncio.run(main())
