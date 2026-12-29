"""待办清单的数据层：只负责 SQLite 建表和读写，不处理 HTTP。"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

# 数据库默认放在 app.py 同目录，这样从哪个目录启动服务都能找到同一个文件
DEFAULT_DB = Path(__file__).with_name("todos.db")


@contextmanager
def connect(db_path=DEFAULT_DB):
    """连接 SQLite，退出 with 时自动提交并关闭连接。

    注意：sqlite3.connect() 本身虽然支持 with，但只管事务、不会关闭连接，
    在 Windows 上会导致 .db 文件一直被占用，所以这里包一层 contextmanager。
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path=DEFAULT_DB):
    """建表（已存在就跳过），服务启动时调用。"""
    with connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )


def row_to_dict(row):
    """把 sqlite3.Row 转成能直接 json.dumps 的字典。"""
    return {
        "id": row["id"],
        "title": row["title"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"],
    }


def get_all_todos(db_path=DEFAULT_DB):
    """按 id 顺序返回全部待办。"""
    with connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
    return [row_to_dict(row) for row in rows]
