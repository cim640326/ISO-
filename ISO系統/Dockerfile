FROM python:3.11-slim

WORKDIR /app

# 安裝編譯相依包 (為 psycopg2 等)
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 使用 Gunicorn 啟動
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
