# Fast Zero

[![pipeline](https://github.com/joaopinheiroc/fast_zero/actions/workflows/pipeline.yml/badge.svg?branch=master)](https://github.com/joaopinheiroc/fast_zero/actions/workflows/pipeline.yml)

API REST de lista de tarefas, com cadastro de usuários e autenticação JWT. Cada usuário gerencia apenas as próprias tarefas.

**Demo:** https://fast-zero-api.onrender.com (a primeira resposta pode levar cerca de 1 minuto)

**Tecnologias:** Python 3.15, FastAPI, Pydantic, SQLAlchemy (assíncrono), Alembic, PostgreSQL, pytest, Docker e GitHub Actions.

## Arquitetura

```mermaid
flowchart LR
    Cliente -->|HTTP| Rotas["Rotas<br/>routers/"]
    Rotas --> Schemas["Validação<br/>schemas.py"]
    Rotas --> Seguranca["Autenticação<br/>security.py"]
    Rotas --> Sessao["Sessão e modelos<br/>database.py, models.py"]
    Seguranca --> Sessao
    Sessao --> Banco[("PostgreSQL")]
```

```text
fast_zero/
├── app.py         # cria a aplicação e registra as rotas
├── routers/       # endpoints de auth, users e todos
├── schemas.py     # formatos de entrada e saída
├── security.py    # hash de senha, criação e validação dos tokens
├── models.py      # tabelas User e Todo
├── database.py    # conexão e sessão do banco
└── settings.py    # configuração por variáveis de ambiente
migrations/        # migrações do Alembic
tests/             # testes automatizados
```

### Autenticação

```mermaid
sequenceDiagram
    participant C as Cliente
    participant A as API
    C->>A: POST /auth/token (e-mail e senha)
    A-->>C: access token + refresh token
    C->>A: GET /todos/ (access token)
    A-->>C: tarefas do usuário
    Note over C,A: access token expira
    C->>A: POST /auth/refresh_token (refresh token)
    A-->>C: novo access token
```

- Senhas são salvas com hash Argon2.
- Cada token tem um tipo, e um não é aceito no lugar do outro.
- Os tokens não ficam no banco, então um refresh token não pode ser revogado antes de expirar.

## Rotas

| Método | Rota | Descrição | Login |
|---|---|---|---|
| POST | `/users/` | Cria uma conta | |
| GET | `/users/` | Lista usuários | sim |
| GET | `/users/{id}` | Busca um usuário | sim |
| PUT | `/users/{id}` | Atualiza a própria conta | sim |
| DELETE | `/users/{id}` | Apaga a própria conta | sim |
| POST | `/auth/token` | Faz login | |
| POST | `/auth/refresh_token` | Gera um novo access token | refresh token |
| POST | `/todos/` | Cria uma tarefa | sim |
| GET | `/todos/` | Lista as próprias tarefas, com paginação e filtros por título, descrição e estado | sim |
| PATCH | `/todos/{id}` | Atualiza uma tarefa | sim |
| DELETE | `/todos/{id}` | Apaga uma tarefa | sim |

## Como rodar

Requer Docker. Crie um arquivo `.env` na raiz:

```env
DATABASE_URL="postgresql+psycopg://app_user:app_password@localhost:5432/app_db"
SECRET_KEY="troque-por-uma-chave-gerada"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

Gere a `SECRET_KEY` com `openssl rand -hex 32`. Depois:

```bash
docker compose up --build
```

A documentação interativa fica em http://localhost:8000, e o Swagger em http://localhost:8000/docs.

Para rodar a API fora do Docker, com [uv](https://docs.astral.sh/uv/) e Python 3.15:

```bash
uv sync
docker compose up -d fastzero_database
uv run alembic upgrade head
uv run task run
```

## Testes

Os testes usam um PostgreSQL real, criado em container pelo testcontainers. Com o Docker em execução e o `.env` criado:

```bash
uv run task test
```

O comando também roda o Ruff antes dos testes e gera o relatório de cobertura em `htmlcov/`. O GitHub Actions executa o mesmo comando a cada push e pull request.

## Diferenças em relação ao curso

- O refresh token é separado do access token, com tipo e validade próprios. No curso, o próprio access token é usado para gerar um novo.
- O token identifica o usuário pelo `id`, e não pelo e-mail. Se um e-mail trocar de dono, tokens antigos não dão acesso à conta nova.
- Ver a lista de usuários exige login, e cada usuário só vê o próprio e-mail. No curso, a lista é pública e mostra todos os e-mails.
- A página inicial é uma documentação interativa feita com Scalar, no lugar do "Olá Mundo!".
- As dependências são gerenciadas com uv, no lugar do Poetry.
- O deploy é feito no Render, no lugar do Fly.io.
- No Docker Compose, um healthcheck verifica se o PostgreSQL já aceita conexões, e só então a API inicia e aplica as migrações. No curso, a API não espera o banco ficar pronto, e as migrações podem falhar na primeira execução.

## Créditos e licença

Projeto desenvolvido a partir do curso [FastAPI do Zero](https://fastapidozero.dunossauro.com/estavel/), de Eduardo Mendes (@dunossauro), com modificações. Assim como o material original, está sob a licença [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), com o texto completo em [LICENSE](LICENSE).
