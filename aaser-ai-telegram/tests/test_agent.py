import asyncio,pytest
from app.agent import Agent,safe_calculate
def test_safe_calculator(): assert safe_calculate("(12+8)*3/2")=="30.0"
@pytest.mark.parametrize("expr",["__import__('os').system('echo unsafe')","open('/tmp/a','w')","2**99","x+1"])
def test_calculator_blocks_unsafe(expr):
 with pytest.raises((ValueError,TypeError)): safe_calculate(expr)
class Store:
 def search(self,user_id,query,limit=5): return [{"role":"user","content":"memory"}]
class Client:
 def __init__(self): self.n=0
 async def complete(self,model,messages,tools=None):
  self.n+=1
  if self.n==1: return {"role":"assistant","content":None,"tool_calls":[{"id":"c1","function":{"name":"calculator","arguments":'{"expression":"7*8"}'}}]}
  assert messages[-1]["role"]=="tool" and '"56"' in messages[-1]["content"]
  return {"role":"assistant","content":"56"}
def test_agent_tool_cycle():
 assert asyncio.run(Agent(Client(),Store()).run("openrouter/free",[{"role":"user","content":"7*8"}],1))=="56"
