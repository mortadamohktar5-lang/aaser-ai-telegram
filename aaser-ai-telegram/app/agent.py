"""Bounded AASER AI agent: safe calculator + user-isolated memory search."""
import ast,json,operator
from typing import Any
from app.ai import AIError
MAX_TOOL_ROUNDS=4
TOOL_SCHEMA=[
 {"type":"function","function":{"name":"calculator","description":"احسب تعبيراً حسابياً بسيطاً بدقة.","parameters":{"type":"object","properties":{"expression":{"type":"string"}},"required":["expression"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"search_memory","description":"ابحث في رسائل المستخدم السابقة المحفوظة في ذاكرته المحلية.","parameters":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"],"additionalProperties":False}}}
]
BIN={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.Pow:operator.pow}
UNARY={ast.UAdd:operator.pos,ast.USub:operator.neg}
def safe_calculate(expression:str)->str:
 if not expression or len(expression)>120: raise ValueError("التعبير فارغ أو طويل جداً.")
 tree=ast.parse(expression,mode="eval")
 def ev(n):
  if isinstance(n,ast.Expression): return ev(n.body)
  if isinstance(n,ast.Constant) and type(n.value) in (int,float): return n.value
  if isinstance(n,ast.BinOp) and type(n.op) in BIN:
   a,b=ev(n.left),ev(n.right)
   if isinstance(n.op,ast.Pow) and abs(b)>8: raise ValueError("الأس كبير جداً.")
   v=BIN[type(n.op)](a,b)
   if abs(v)>10**15: raise ValueError("الناتج أكبر من الحد المسموح.")
   return v
  if isinstance(n,ast.UnaryOp) and type(n.op) in UNARY: return UNARY[type(n.op)](ev(n.operand))
  raise ValueError("هذه العملية غير مسموحة.")
 return str(ev(tree))
class Agent:
 def __init__(self,client:Any,store:Any,max_rounds:int=MAX_TOOL_ROUNDS): self.client,self.store,self.max_rounds=client,store,max_rounds
 async def run(self,model:str,messages:list[dict],user_id:int)->str:
  conversation=list(messages)
  for _ in range(self.max_rounds+1):
   reply=await self.client.complete(model,conversation,tools=TOOL_SCHEMA)
   calls=reply.get("tool_calls") or []
   if not calls:
    content=reply.get("content")
    if isinstance(content,list): content="\n".join(str(p.get("text","")) for p in content if isinstance(p,dict))
    if not isinstance(content,str) or not content.strip(): raise AIError("لم يُرجع الوكيل إجابة نصية.")
    return content.strip()
   conversation.append(reply)
   for call in calls:
    fn=call.get("function") or {}
    try:
     args=json.loads(fn.get("arguments") or "{}")
     if not isinstance(args,dict): raise ValueError("وسائط الأداة يجب أن تكون كائناً.")
     result=self._execute(fn.get("name"),args,user_id)
    except (ValueError,TypeError,json.JSONDecodeError,ArithmeticError,SyntaxError) as exc: result={"error":str(exc)}
    conversation.append({"role":"tool","tool_call_id":call.get("id",""),"content":json.dumps(result,ensure_ascii=False)[:4000]})
  raise AIError("وصل الوكيل إلى الحد الأقصى لخطوات الأدوات؛ أعد صياغة المهمة.")
 def _execute(self,name,args,user_id):
  if name=="calculator": return {"result":safe_calculate(str(args.get("expression","")))}
  if name=="search_memory":
   q=str(args.get("query","")).strip()
   if not q or len(q)>120: raise ValueError("أدخل عبارة بحث بين 1 و120 حرفاً.")
   return {"matches":self.store.search(user_id,q,limit=5)}
  raise ValueError("الأداة المطلوبة غير متاحة.")
