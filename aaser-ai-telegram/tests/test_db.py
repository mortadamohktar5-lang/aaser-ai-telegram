from app.db import ChatStore

def test_history_and_clear(tmp_path):
    db = ChatStore(str(tmp_path / "db.sqlite3"))
    db.add(7, "user", "hello")
    db.add(7, "assistant", "hi")
    assert db.history(7, 12) == [{"role": "user", "content": "hello"}, {"role": "assistant", "content": "hi"}]
    db.clear(7)
    assert db.history(7, 12) == []
