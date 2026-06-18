import httpx
from aiogram import Router, F
from aiogram.types import Message
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import API_URL

router = Router()

DAYS = {
    1: "Dushanba",
    2: "Seshanba",
    3: "Chorshanba",
    4: "Payshanba",
    5: "Juma",
    6: "Shanba"
}

def format_schedule(data: dict) -> str:
    text = ""
    for day, lessons in data.items():
        text += f"\n📅 {day}\n"
        for lesson in lessons:
            text += f"  {lesson['lesson']}-dars | {lesson['time']} | {lesson['subject']} | {lesson['room']} | {lesson['teacher']}\n"
    return text

# Haftalik jadval
@router.message(F.text == "📅 Haftalik jadval")
async def weekly_schedule(message: Message):
    telegram_id = message.from_user.id

    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/users/{telegram_id}")
    
    user_data = response.json()
    group_id = user_data['group_id']

    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/schedule/group/{group_id}")

    if response.status_code == 404:
        await message.answer("Jadval topilmadi!")
        return

    data = response.json()
    text = format_schedule(data)
    await message.answer(text)

# Bugungi jadval
@router.message(F.text == "📆 Bugungi jadval")
async def today_schedule(message: Message):
    telegram_id = message.from_user.id
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/users/{telegram_id}")
    
    user_data = response.json()
    group_id = user_data['group_id']

    today = datetime.now().weekday() + 1  

    if today > 6:
        await message.answer("Bugun dam olish kuni! 🎉")
        return

    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/schedule/group/{group_id}/day/{today}")

    if response.status_code == 404:
        await message.answer("Bugun dars yo'q! 🎉")
        return

    data = response.json()
    text = f"📅 {data['day']}\n"
    for lesson in data['lessons']:
        text += f"  {lesson['lesson']}-dars | {lesson['time']} | {lesson['subject']} | {lesson['room']} | {lesson['teacher']}\n"

    await message.answer(text)