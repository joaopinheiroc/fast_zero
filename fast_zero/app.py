from fastapi import FastAPI
from scalar_fastapi import AgentScalarConfig, Theme, get_scalar_api_reference

from fast_zero.routers import auth, todos, users

SCALAR_JS_URL = 'https://cdn.jsdelivr.net/npm/@scalar/api-reference@1.89.0'

app = FastAPI(
    title='Fast Zero',
    description=(
        'API de lista de tarefas com autenticação JWT. '
        'Crie uma conta em `POST /users/`, faça login com o e-mail no campo '
        '`username` e teste as rotas de tarefas.'
    ),
    openapi_tags=[
        {'name': 'Usuários', 'description': 'Cadastro e gestão da conta.'},
        {
            'name': 'Autenticação',
            'description': 'Login e renovação do acesso.',
        },
        {'name': 'Tarefas', 'description': 'Tarefas do usuário logado.'},
    ],
)

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(todos.router)


@app.get('/', include_in_schema=False)
async def api_reference():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
        scalar_js_url=SCALAR_JS_URL,
        theme=Theme.PURPLE,
        authentication={'preferredSecurityScheme': 'OAuth2PasswordBearer'},
        default_open_all_tags=True,
        document_download_type='none',
        hide_client_button=True,
        hide_models=True,
        show_developer_tools='never',
        hide_open_in_ai_links=True,
        agent=AgentScalarConfig(disabled=True),
        telemetry=False,
    )
