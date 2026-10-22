from fastapi import FastAPI

from fast_zero.routers import auth, users

app = FastAPI(title='Aprendendo FastAPI')

app.include_router(users.router)
app.include_router(auth.router)
