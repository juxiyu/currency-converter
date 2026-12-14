# Конвертер валют

Backend на FastAPI + PostgreSQL: конвертирует сумму по актуальному курсу и хранит историю операций.
Курсы предоставляет [Exchange Rate API](https://www.exchangerate-api.com).

## Запуск

Нужен Docker (Docker Desktop).

```bash
cp .env.example .env      # Windows: copy .env.example .env
# откройте .env и задайте свой пароль
docker compose up -d --build
```

Swagger UI: http://localhost:8000/docs

Остановка: `docker compose down` (данные сохраняются в томе `pgdata`).

## Методы API

| Метод | Путь | Назначение |
|---|---|---|
| GET | /health | проверка работоспособности |
| GET | /rates/{base} | курсы относительно валюты |
| POST | /conversions | конвертировать и сохранить |
| GET | /conversions | история |
| GET | /conversions/{id} | одна запись |
| DELETE | /conversions/{id} | удалить запись |
