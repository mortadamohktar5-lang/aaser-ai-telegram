import sqlite3
from pathlib import Path
class ChatStore:
 def __init__(self,path:str):
  self.path=path
  Path(path).parent.mkdir(parents=True,exist_ok=True)
  with self.connect() as db:
   db.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER NOT NULL,role TEXT NOT NULL CHECK(role IN ('user','assistant')),content TEXT NOT NULL,created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
   db.execute("CREATE INDEX IF NOT EXISTS idx_messages_user_id_id ON messages(user_id,id)")
 def connect(self): return sqlite3.connect(self.path)
 def add(self,user_id:int,role:str,content:str):
  if role not in ("user","assistant"): raise ValueError("Invalid role")
  with self.connect() as db: db.execute("INSERT INTO messages(user_id,role,content) VALUES(?,?,?)",(user_id,role,content))
 def history(self,user_id:int,limit:int):
  with self.connect() as db: rows=db.execute("SELECT role,content FROM messages WHERE user_id=? ORDER BY id DESC LIMIT ?",(user_id,limit)).fetchall()
  return [{"role":r,"content":c} for r,c in reversed(rows)]
 def search(self,user_id:int,query:str,limit:int=5):
  with self.connect() as db:
   rows=db.execute("SELECT role,content,created_at FROM messages WHERE user_id=? AND content LIKE ? ORDER BY id DESC LIMIT ?",(user_id,f"%{query}%",limit)).fetchall()
  return [{"role":r,"content":c[:1000],"created_at":t} for r,c,t in rows]
 def clear(self,user_id:int):
  with self.connect() as db: db.execute("DELETE FROM messages WHERE user_id=?",(user_id,))
