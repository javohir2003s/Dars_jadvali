from fastapi import FastAPI
from database import get_db
from routers import users, groups, teachers, schedule

app = FastAPI()

app.include_router(users.router)
app.include_router(groups.router)
app.include_router(teachers.router)
app.include_router(schedule.router)