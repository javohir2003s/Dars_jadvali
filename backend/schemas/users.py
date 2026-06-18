from pydantic import BaseModel

class UserCreate(BaseModel):
    telegram_id: int
    full_name: str
    phone_number: str
    role: str = 'student'
    group_id: int

class UserUpdate(BaseModel):
    full_name: str | None = None
    role: str | None = None

    