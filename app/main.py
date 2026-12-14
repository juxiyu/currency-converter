"""Конвертер валют с историей операций."""
from contextlib import asynccontextmanager
from decimal import ROUND_HALF_UP, Decimal

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import rates, schemas
from app.database import Base, engine, get_db
from app.models import Conversion


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # создаёт таблицы при первом запуске
    yield


app = FastAPI(
    title="Конвертер валют",
    description="Конвертация валют по актуальному курсу с сохранением истории. "
    "Курсы: https://www.exchangerate-api.com",
    version="1.0.0",
    lifespan=lifespan,
)


def find_conversion(conversion_id: int, db: Session) -> Conversion:
    conversion = db.get(Conversion, conversion_id)
    if conversion is None:
        raise HTTPException(404, "Запись не найдена")
    return conversion


@app.get("/health", summary="Проверка работоспособности")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.get("/rates/{base}", response_model=schemas.RatesResponse,
         summary="Курсы относительно выбранной валюты")
def read_rates(base: str):
    return {"base": base.upper(), "rates": rates.get_rates(base), "source": rates.SOURCE}


@app.post("/conversions", response_model=schemas.ConversionResponse,
          status_code=201, summary="Конвертировать сумму и сохранить в историю")
def create_conversion(request: schemas.ConversionRequest, db: Session = Depends(get_db)):
    source = request.from_currency.upper()
    target = request.to_currency.upper()
    table = rates.get_rates(source)
    if target not in table:
        raise HTTPException(404, f"Неизвестная валюта: {target}")

    rate = table[target]
    result = (request.amount * rate).quantize(Decimal("0.01"), ROUND_HALF_UP)
    conversion = Conversion(from_currency=source, to_currency=target,
                            amount=request.amount, rate=rate, result=result)
    db.add(conversion)
    db.commit()
    db.refresh(conversion)
    return conversion


@app.get("/conversions", response_model=list[schemas.ConversionResponse],
         summary="История конвертаций")
def list_conversions(limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    query = select(Conversion).order_by(Conversion.id.desc()).limit(limit)
    return db.scalars(query).all()


@app.get("/conversions/{conversion_id}", response_model=schemas.ConversionResponse,
         summary="Одна запись из истории")
def read_conversion(conversion_id: int, db: Session = Depends(get_db)):
    return find_conversion(conversion_id, db)


@app.delete("/conversions/{conversion_id}", status_code=204,
            summary="Удалить запись из истории")
def delete_conversion(conversion_id: int, db: Session = Depends(get_db)):
    db.delete(find_conversion(conversion_id, db))
    db.commit()
    return Response(status_code=204)
