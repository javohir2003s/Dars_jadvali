from fastapi import APIRouter, HTTPException
from database import get_db
from schemas.users import UserCreate, UserUpdate


router = APIRouter(prefix="/users", tags=["users"])

@router.get("/")
def get_all_users():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, telegram_id, full_name, role, created_at FROM users")
        users = cursor.fetchall()
        
    return [
        {"id": u[0], "telegram_id": u[1], "full_name": u[2], "role": u[3], "created_at": u[4]}
            for u in users
    ]


@router.get("/{user_id}")
def get_user(user_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, telegram_id, full_name, phone_number, role, group_id, created_at FROM users WHERE telegram_id = %s", (user_id,))
        user = cursor.fetchone()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user[0], "telegram_id": user[1], "full_name": user[2], "role": user[3], "group_id": user[5], "created_at": user[6]}


@router.post("/")
def create_user(user: UserCreate):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users(telegram_id, full_name, phone_number, role, group_id) VALUES(%s, %s, %s, %s, %s) RETURNING id",
            (user.telegram_id, user.full_name, user.phone_number, user.role, user.group_id)
        )
        new_id = cursor.fetchone()[0]
        conn.commit()

    return {"id": new_id, "message": "User yaratildi"}
