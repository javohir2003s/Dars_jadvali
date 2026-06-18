from aiogram.fsm.state import State, StatesGroup

class Registration(StatesGroup):
    waiting_phone = State()
    waiting_group = State()