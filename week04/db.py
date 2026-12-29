"""待办清单的数据层：只负责 SQLite 建表和读写，不处理 HTTP。"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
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


def get_todo(todo_id, db_path=DEFAULT_DB):
    """按 id 查单条待办；查不到返回 None。"""
    with connect(db_path) as conn:
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    return row_to_dict(row) if row is not None else None


def search_todos(keyword, db_path=DEFAULT_DB):
    """按标题模糊搜索关键词。

    用参数化查询防 SQL 注入；把 % 和 _ 转义掉，避免用户输入的通配符被当成 SQL 语法。
    """
    escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM todos WHERE title LIKE ? ESCAPE '\\' ORDER BY id",
            (f"%{escaped}%",),
        ).fetchall()
    return [row_to_dict(row) for row in rows]


def create_todo(title, completed=False, db_path=DEFAULT_DB):
    """插入一条待办并返回刚插入的记录（含自增 id 和创建时间）。"""
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with connect(db_path) as conn:
        cur = conn.execute(
            "INSERT INTO todos (title, completed, created_at) VALUES (?, ?, ?)",
            (title, int(completed), created_at),
        )
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (cur.lastrowid,)).fetchone()
    return row_to_dict(row)
