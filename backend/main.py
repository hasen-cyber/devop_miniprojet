from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class Task(BaseModel):
    title: str
    done: bool = False

tasks = {}
next_id = 1

@app.get("/")
def home():
    return {"message": "API is running"}

@app.post("/tasks")
def create_task(task: Task):
    global next_id
    tasks[next_id] = task.model_dump()
    created = {"id": next_id, **tasks[next_id]}
    next_id += 1
    return created

@app.get("/tasks")
def list_tasks():
    return [{"id": i, **t} for i, t in tasks.items()]

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: Task):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    tasks[task_id] = task.model_dump()
    return {"id": task_id, **tasks[task_id]}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
    return {"deleted": task_id}
