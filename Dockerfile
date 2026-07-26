FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

copy requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

copy . .

CMD ["python","-m","app.main"]