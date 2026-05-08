# v1 jiajing@163.com | Python 3.11 + FastAPI
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update -qq && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

COPY . .
ENV DATABASE_URL=sqlite:////app/data/user_portrait.db

RUN mkdir -p /app/data

EXPOSE 8000

CMD sh -c "python -c \"from app.database import init_db; init_db()\" && python run_seed.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"
