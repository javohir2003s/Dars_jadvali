from fastapi import APIRouter, HTTPException
from database import get_db

router = APIRouter(prefix="/groups", tags=["groups"])

# Barcha guruhlar
@router.get("/")
def get_all_groups():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM groups")
        groups = cursor.fetchall()
    return [{"id": g[0], "name": g[1]} for g in groups]

# Bitta guruh
@router.get("/{group_id}")
def get_group(group_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM groups WHERE id = %s", (group_id,))
        group = cursor.fetchone()
    if not group:
        raise HTTPException(status_code=404, detail="Guruh topilmadi")
    return {"id": group[0], "name": group[1]}

# Guruh yaratish
@router.post("/")
def create_group(name: str):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO groups (name) VALUES (%s) RETURNING id", (name,))
        new_id = cursor.fetchone()[0]
        conn.commit()
    return {"id": new_id, "message": "Guruh yaratildi"}

# Guruh o'chirish
@router.delete("/{group_id}")
def delete_group(group_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM groups WHERE id = %s RETURNING id", (group_id,))
        deleted = cursor.fetchone()
        conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Guruh topilmadi")
    return {"message": "Guruh o'chirildi"}