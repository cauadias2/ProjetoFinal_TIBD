"""Schemas Pydantic dos payloads de entrada/saída."""

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


# ---------- entradas ----------

class FlightReservationIn(BaseModel):
    customer_id: int
    flight_id:   int
    seats:       int = Field(ge=1, le=9)


class HotelReservationIn(BaseModel):
    customer_id: int
    room_id:     int
    check_in:    date
    check_out:   date


class PackageReservationIn(BaseModel):
    customer_id: int
    flight_id:   int
    seats:       int = Field(ge=1, le=9)
    room_id:     int
    check_in:    date
    check_out:   date


class PaymentIn(BaseModel):
    amount:                float = Field(ge=0)
    method:                Literal["credit_card", "debit_card", "pix", "boleto"]
    status:                Literal["pending", "paid", "refunded"] = "paid"
    flight_reservation_id: Optional[int] = None
    hotel_reservation_id:  Optional[int] = None


# saídas 

class Message(BaseModel):
    detail: str


class CreatedId(BaseModel):
    id: int
