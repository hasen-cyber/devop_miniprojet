import os
import time
import psycopg
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081"],
    allow_methods=["*"],
    allow_headers=["*"],
)
DB_URL = (
    f"postgresql://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}"
    f"@{os.environ.get('DB_HOST', 'db')}:5432/{os.environ['POSTGRES_DB']}"
)


class Task(BaseModel):
    title: str
    done: bool = False


def init_db():
    for _ in range(30):
        try:
            with psycopg.connect(DB_URL) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS tasks ("
                    "id SERIAL PRIMARY KEY, "
                    "title TEXT NOT NULL, "
                    "done BOOLEAN NOT NULL DEFAULT FALSE)"
                )
            return
        except psycopg.OperationalError:
            time.sleep(1)
    raise RuntimeError("Database not reachable")


init_db()


@app.get("/")
def home():
    return {"message": "API is running"}


@app.post("/tasks")
def create_task(task: Task):
    with psycopg.connect(DB_URL) as conn:
        row = conn.execute(
            "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id",
            (task.title, task.done),
        ).fetchone()
    return {"id": row[0], "title": task.title, "done": task.done}


@app.get("/tasks")
def list_tasks():
    with psycopg.connect(DB_URL) as conn:
        rows = conn.execute(
            "SELECT id, title, done FROM tasks ORDER BY id"
        ).fetchall()
    return [{"id": r[0], "title": r[1], "done": r[2]} for r in rows]


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    with psycopg.connect(DB_URL) as conn:
        cur = conn.execute(
            "UPDATE tasks SET title = %s, done = %s WHERE id = %s",
            (task.title, task.done, task_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
    return {"id": task_id, "title": task.title, "done": task.done}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with psycopg.connect(DB_URL) as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")
    return {"deleted": task_id}
