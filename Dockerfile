FROM python:3.15.2-slim
ENV UV_VIRTUALENVS_CREATE=false

WORKDIR app/
COPY . .

RUN pip install uv 

RUN uv sync --locked --no-dev --no-install-project

EXPOSE 8000
CMD ["uv", "run", "--no-sync", "uvicorn", "--host", "0.0.0.0", "fast_zero.app:app"]