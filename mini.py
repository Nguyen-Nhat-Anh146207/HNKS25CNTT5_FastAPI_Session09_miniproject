from fastapi import FastAPI, Request, Query, HTTPException, status
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from typing import Any
app = FastAPI()

tasks_db = [
    {
        "id": 1, 
        "title": "Thiet ke database Shop AI", 
        "description": "Xay dung bang va toi uu index", 
        "assignee": "QuyDev", 
        "priority": 1, 
        "status": "todo",
        "created_at": "2026-07-01T09:00:00Z"
    },
    {
        "id": 2, 
        "title": "Code bo API Authen", 
        "description": "Trien khai filter verify JWT token", 
        "assignee": "FixerQ", 
        "priority": 2, 
        "status": "done",
        "created_at": "2026-07-01T10:00:00Z"
    }
]

def envelope( status_code: int, message: str, data: Any, error: Any, path: str
):
    return {
        "statusCode": status_code,
        "message": message,
        "data": data,
        "error": error,
        "timestamp": datetime.now().isoformat() + "Z",
        "path": path
    }

class TaskCreateSchema(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: str = Field(..., min_length=1)
    assignee: str = Field(..., min_length=1)
    priority: int = Field(..., ge=1, le=5)
    
class TaskStatusUpdateSchema(BaseModel):
    status: str = Field(..., min_length=1)
# 1
@app.get("/tasks")
def get_all_tasks(request: Request, status: Optional[str] = Query(default=None)):
    if status:
        result = [
            task for task in tasks_db if task["status"].lower() == status.lower()
        ]
    else:
        result = tasks_db
    return envelope(
        status_code=200,
        message="Lấy danh sách công việc thành công!",
        data=result,
        error=None,
        path=request.url.path
    )
    
# 2
@app.post("/tasks", status_code=status.HTTP_201_CREATED)
async def create_task(task_in: TaskCreateSchema, request: Request):

    for task in tasks_db:
        if task["title"] == task_in.title:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Lỗi: Tiêu đề công việc này đã tồn tại trong nhóm!",
                    "error": "ERR-TASK-01: Task conflict: Title field duplicates an existing record."
                }
            )
    if tasks_db:
        new_id = max(task["id"] for task in tasks_db) + 1
    else:
        new_id = 1
    new_task = {
        "id": new_id,
        "title": task_in.title,
        "description": task_in.description,
        "assignee": task_in.assignee,
        "priority": task_in.priority,
        "status": "todo",
        "created_at": datetime.now().isoformat() + "Z"
    }

    tasks_db.append(new_task)
    return envelope(
        status_code=201,
        message="Khởi tạo công việc mới thành công!",
        data=new_task,
        error=None,
        path=request.url.path
    )

#3 
@app.put("/tasks/{task_id}")
def update_task_status(task_id: int, status_in: TaskStatusUpdateSchema, request: Request):
    for task in tasks_db:
        if task["id"] == task_id:
            if task["status"] == "done":
                raise HTTPException(
                    status_code=400,
                    detail={
                        "message": "Lỗi: Công việc đã hoàn thành, không thể cập nhật!",
                        "error": "ERR-TASK-04: Completed task cannot be updated."
                    })
            task["status"] = status_in.status
            return envelope(
                status_code=200,
                message="Cập nhật tiến độ công việc thành công!",
                data=task,
                error=None,
                path=request.url.path
            )
    raise HTTPException(
        status_code=404,
        detail={
            "message": "Lỗi: Không tìm thấy công việc!",
            "error": "ERR-TASK-03: Task ID does not exist."
        })

# 4
def calculate_team_metrics():
    total_tasks = len(tasks_db)
    completed_tasks = 0
    for task in tasks_db:
        if task["status"] == "done":
            completed_tasks += 1
    if total_tasks == 0:
        completion_rate_percentage = 0
    else:
        completion_rate_percentage = round( (completed_tasks / total_tasks) * 100, 2 )
    return (
        total_tasks,
        completed_tasks,
        completion_rate_percentage
    )

@app.get("/tasks/analytics/dashboard")
def get_dashboard_analytics(request: Request):
    total_tasks, completed_tasks, completion_rate_percentage = calculate_team_metrics()
    dashboard = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate_percentage": completion_rate_percentage
    }
    return envelope(
        status_code=200,
        message="Lấy số liệu thống kê hiệu suất nhóm thành công!",
        data=dashboard,
        error=None,
        path=request.url.path
    )