from fastapi import APIRouter, HTTPException
from database import get_db

router = APIRouter(prefix="/teachers", tags=["teachers"])

# Barcha o'qituvchilar
@router.get("/")
def get_all_teachers():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, full_name FROM teachers")
        teachers = cursor.fetchall()
    return [{"id": t[0], "full_name": t[1]} for t in teachers]

# Bitta o'qituvchi
@router.get("/{teacher_id}")
def get_teacher(teacher_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, full_name FROM teachers WHERE id = %s", (teacher_id,))
        teacher = cursor.fetchone()
    if not teacher:
        raise HTTPException(status_code=404, detail="O'qituvchi topilmadi")
    return {"id": teacher[0], "full_name": teacher[1]}

# O'qituvchi yaratish
@router.post("/")
def create_teacher(full_name: str):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO teachers (full_name) VALUES (%s) RETURNING id", (full_name,))
        new_id = cursor.fetchone()[0]
        conn.commit()
    return {"id": new_id, "message": "O'qituvchi yaratildi"}

# O'qituvchi o'chirish
@router.delete("/{teacher_id}")
def delete_teacher(teacher_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM teachers WHERE id = %s RETURNING id", (teacher_id,))
        deleted = cursor.fetchone()
        conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="O'qituvchi topilmadi")
    return {"message": "O'qituvchi o'chirildi"}