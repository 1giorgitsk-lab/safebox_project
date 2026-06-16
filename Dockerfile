# ვიყენებთ მსუბუქ Python იმიჯს
FROM python:3.11-slim

# გარემო ცვლადები Python-ისთვის
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# სისტემური დამოკიდებულებების ინსტალაცია (PostgreSQL კლიენტისთვის)
RUN apt-get update && apt-get install -y gcc libpq-dev && apt-get clean

# პითონის პაკეტების ინსტალაცია
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# კოდის კოპირება
COPY . /app/

# პორტი
EXPOSE 8000