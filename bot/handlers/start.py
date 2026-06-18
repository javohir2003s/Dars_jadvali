import httpx
from aiogram import Router, F
from aiogram.types import Message, Contact, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from states.registration import Registration
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import API_URL

router = Router()


# /start bosganda
@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    telegram_id = message.from_user.id

    # Bazada bormi tekshiramiz
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/users/{telegram_id}")

    if response.status_code == 200:
        # Bor — menyu chiqaramiz
        kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="📅 Haftalik jadval")],
                [KeyboardButton(text="📆 Bugungi jadval")],
            ],
            resize_keyboard=True
        )
        await message.answer(f"Xush kelibsiz! 👋", reply_markup=kb)
    else:
        # Yo'q — telefon so'raymiz
        kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)],
            ],
            resize_keyboard=True,
            one_time_keyboard=True
        )
        await state.set_state(Registration.waiting_phone)
        await message.answer("Telefon raqamingizni yuboring:", reply_markup=kb)

# Telefon kelganda
@router.message(Registration.waiting_phone, F.contact)
async def phone_handler(message: Message, state: FSMContext):
    phone = message.contact.phone_number
    await state.update_data(phone=phone)

    # Guruhlar ro'yxatini olamiz
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/groups/")
    
    groups_data = response.json()

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=g["name"])] for g in groups_data],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await state.set_state(Registration.waiting_group)
    await message.answer("Guruhingizni tanlang:", reply_markup=kb)

# Guruh tanlanganda
@router.message(Registration.waiting_group)
async def group_handler(message: Message, state: FSMContext):
    group_name = message.text
    data = await state.get_data()
    phone = data.get("phone")
    phone = f"+{phone}"
    # Guruh ID sini olamiz
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/groups/")
    
    groups_data = response.json()
    group = next((g for g in groups_data if g["name"] == group_name), None)

    if not group:
        await message.answer("Guruh topilmadi, qaytadan tanlang!")
        return

    print(group["id"])
    # Userni bazaga yozamiz
    async with httpx.AsyncClient() as client:
        await client.post(f"{API_URL}/users/", json={
            "telegram_id": message.from_user.id,
            "full_name": message.from_user.full_name,
            "phone_number": phone,
            "role": "student",
            "group_id": group["id"]
        })

    await state.clear()

    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Haftalik jadval")],
            [KeyboardButton(text="📆 Bugungi jadval")],
        ],
        resize_keyboard=True
    )
    await message.answer(f"Ro'yxatdan o'tdingiz! 🎉", reply_markup=kb)