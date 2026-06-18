from fastapi import APIRouter, HTTPException
from database import get_db

router = APIRouter(prefix="/schedule", tags=["schedule"])

DAYS = {
    1: "Dushanba",
    2: "Seshanba",
    3: "Chorshanba",
    4: "Payshanba",
    5: "Juma",
    6: "Shanba"
}

DAYS_REVERSE = {v: k for k, v in DAYS.items()}

LESSON_TIMES = {
    1: "08:00 - 09:20",
    2: "09:30 - 10:50",
    3: "11:00 - 12:20",
    4: "13:00 - 14:20",
    5: "14:30 - 15:50",
    6: "16:00 - 17:20",
    7: "17:30 - 18:50",
    8: "19:00 - 20:20",
}

# Guruh bo'yicha to'liq haftalik jadval
@router.get("/group/{group_id}")
def get_schedule_by_group(group_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                s.day_of_week,
                s.lesson_number,
                s.room,
                sub.name AS subject,
                u.full_name AS teacher
            FROM schedule s
            JOIN subjects sub ON s.subject_id = sub.id
            JOIN users u ON sub.teacher_id = u.id
            WHERE s.group_id = %s
            ORDER BY s.day_of_week, s.lesson_number
        """, (group_id,))
        rows = cursor.fetchall()

    if not rows:
        raise HTTPException(status_code=404, detail="Jadval topilmadi")

    result = {}
    for row in rows:
        day_name = DAYS.get(row[0], "Noma'lum")
        if day_name not in result:
            result[day_name] = []
        result[day_name].append({
            "lesson": row[1],
            "time": LESSON_TIMES.get(row[1]),
            "room": row[2],
            "subject": row[3],
            "teacher": row[4]
        })

    return result

# Guruh + kun bo'yicha jadval
@router.get("/group/{group_id}/day/{day_of_week}")
def get_schedule_by_day(group_id: int, day_of_week: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                s.lesson_number,
                s.room,
                sub.name AS subject,
                u.full_name AS teacher
            FROM schedule s
            JOIN subjects sub ON s.subject_id = sub.id
            JOIN users u ON sub.teacher_id = u.id
            WHERE s.group_id = %s AND s.day_of_week = %s
            ORDER BY s.lesson_number
        """, (group_id, day_of_week))
        rows = cursor.fetchall()

    if not rows:
        raise HTTPException(status_code=404, detail="Jadval topilmadi")

    return {
        "day": DAYS.get(day_of_week),
        "lessons": [
            {
                "lesson": row[0],
                "time": LESSON_TIMES.get(row[0]),
                "room": row[1],
                "subject": row[2],
                "teacher": row[3]
            }
            for row in rows
        ]
    }

# Telegram ID bo'yicha o'z haftalik jadvalini olish
@router.get("/my/{telegram_id}")
def get_my_schedule(telegram_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT group_id FROM users WHERE telegram_id = %s", (telegram_id,))
        user = cursor.fetchone()

        if not user:
            raise HTTPException(status_code=404, detail="User topilmadi")
        if not user[0]:
            raise HTTPException(status_code=400, detail="Guruh belgilanmagan")

        group_id = user[0]

        cursor.execute("""
            SELECT 
                s.day_of_week,
                s.lesson_number,
                s.room,
                sub.name AS subject,
                u.full_name AS teacher
            FROM schedule s
            JOIN subjects sub ON s.subject_id = sub.id
            JOIN users u ON sub.teacher_id = u.id
            WHERE s.group_id = %s
            ORDER BY s.day_of_week, s.lesson_number
        """, (group_id,))
        rows = cursor.fetchall()

    if not rows:
        raise HTTPException(status_code=404, detail="Jadval topilmadi")

    result = {}
    for row in rows:
        day_name = DAYS.get(row[0], "Noma'lum")
        if day_name not in result:
            result[day_name] = []
        result[day_name].append({
            "lesson": row[1],
            "time": LESSON_TIMES.get(row[1]),
            "room": row[2],
            "subject": row[3],
            "teacher": row[4]
        })

    return result

# Telegram ID + kun bo'yicha jadval
@router.get("/my/{telegram_id}/day/{day_of_week}")
def get_my_schedule_by_day(telegram_id: int, day_of_week: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT group_id FROM users WHERE telegram_id = %s", (telegram_id,))
        user = cursor.fetchone()

        if not user:
            raise HTTPException(status_code=404, detail="User topilmadi")
        if not user[0]:
            raise HTTPException(status_code=400, detail="Guruh belgilanmagan")

        group_id = user[0]

        cursor.execute("""
            SELECT 
                s.lesson_number,
                s.room,
                sub.name AS subject,
                u.full_name AS teacher
            FROM schedule s
            JOIN subjects sub ON s.subject_id = sub.id
            JOIN users u ON sub.teacher_id = u.id
            WHERE s.group_id = %s AND s.day_of_week = %s
            ORDER BY s.lesson_number
        """, (group_id, day_of_week))
        rows = cursor.fetchall()

    if not rows:
        raise HTTPException(status_code=404, detail="Jadval topilmadi")

    return