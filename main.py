# main.py : Serveur FastAPI pour le GADOUR Bridge (PC Central)
from fastapi import FastAPI
from pydantic import BaseModel
import os
import sqlite3

app = FastAPI(title="GADOUR Local Server", version="1.0")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "gadour.db")


class ToolRequestCreate(BaseModel):
    operator_name: str
    workstation: str
    tool_requested: str
    quantity: int = 1
    priority: str = "Normal"


class RobotStatusUpdate(BaseModel):
    task_id: int
    status: str  # 'In delivery', 'Delivered', 'Failed'


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.post("/api/requests")
def create_tool_request(req: ToolRequestCreate):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO tool_requests (operator_name, workstation, tool_requested, quantity, priority, status)
        VALUES (?, ?, ?, ?, ?, 'Pending')
        """,
        (req.operator_name, req.workstation, req.tool_requested, req.quantity, req.priority),
    )
    conn.commit()
    task_id = cursor.lastrowid
    conn.close()
    return {"message": "Demande créée avec succès", "task_id": task_id}


@app.get("/robot/next-task")
def get_next_task():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, tool_requested, workstation, quantity
        FROM tool_requests
        WHERE status = 'Assigned'
        ORDER BY priority DESC, id ASC
        LIMIT 1
        """
    )
    task = cursor.fetchone()
    conn.close()

    if not task:
        return {"task": None, "message": "Aucune tâche en attente"}

    return {
        "task": {
            "id": task["id"],
            "tool": task["tool_requested"],
            "destination": task["workstation"],
            "quantity": task["quantity"],
        }
    }


@app.post("/robot/status")
def update_robot_status(update: RobotStatusUpdate):
    conn = get_db()
    cursor = conn.cursor()

    if update.status == "In delivery":
        cursor.execute(
            """
            UPDATE tool_requests
            SET status = ?, assigned_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (update.status, update.task_id),
        )
    elif update.status in ["Delivered", "Failed"]:
        cursor.execute(
            """
            UPDATE tool_requests
            SET status = ?, completed_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (update.status, update.task_id),
        )
    else:
        cursor.execute(
            """
            UPDATE tool_requests
            SET status = ?
            WHERE id = ?
            """,
            (update.status, update.task_id),
        )

    conn.commit()
    conn.close()
    return {"message": f"Statut mis à jour avec succès à '{update.status}'"}