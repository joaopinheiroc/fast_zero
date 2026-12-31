from fastapi import FastAPI

from fast_zero.routers import auth, todos, users

app = FastAPI(
    title='Fast Zero',
    description=(
        'API de lista de tarefas com autenticação JWT. '
        'Crie uma conta em `POST /users/`, clique em **Authorize** e entre '
        'com o e-mail no campo `username`.'
    ),
)

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(todos.router)
