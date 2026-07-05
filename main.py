from fastapi import FastAPI, HTTPException, Query, status, Response
from pydantic import BaseModel, Field
from typing import Literal

app = FastAPI(
    title="Co-working Space API"
)

desks = [
    {
        "id": 1,
        "desk_number": "DSK-A-01",
        "zone": "Zone A - Quiet Space",
        "price_per_day": 150000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 2,
        "desk_number": "DSK-B-02",
        "zone": "Zone B - Creative",
        "price_per_day": 200000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 3,
        "desk_number": "DSK-C-03",
        "zone": "Zone C - Panoramic",
        "price_per_day": 250000.0,
        "status": "MAINTENANCE"
    }
]

bookings = [
    {
        "id": 1,
        "desk_id": 1,
        "customer_name": "Nguyen Van A",
        "booking_date": "2026-07-01",
        "payment_status": "PAID"
    }
]

class DeskCreate(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float = Field(..., gt=0)
    status: Literal[
        "AVAILABLE",
        "UNAVAILABLE",
        "MAINTENANCE"
    ]


class DeskUpdate(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float = Field(..., gt=0)
    status: Literal[
        "AVAILABLE",
        "UNAVAILABLE",
        "MAINTENANCE"
    ]
    
class BookingCreate(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: Literal[
        "PENDING",
        "PAID",
        "CANCELLED"
    ]
    
@app.post("/desks", status_code=status.HTTP_201_CREATED)
def create_desk(desk: DeskCreate):

    for item in desks:
        if item["desk_number"] == desk.desk_number:
            raise HTTPException(
                status_code=400,
                detail="Desk number already exists"
            )

    new_id = max([d["id"] for d in desks], default=0) + 1

    new_desk = {
        "id": new_id,
        "desk_number": desk.desk_number,
        "zone": desk.zone,
        "price_per_day": desk.price_per_day,
        "status": desk.status
    }

    desks.append(new_desk)

    return new_desk

@app.get("/desks")
def get_desks(
    zone_keyword: str | None = Query(None),
    max_price: float | None = Query(None),
    status: str | None = Query(None)
):

    result = desks

    if zone_keyword:
        result = [
            desk for desk in result
            if zone_keyword.lower() in desk["zone"].lower()
        ]

    if max_price is not None:
        result = [
            desk for desk in result
            if desk["price_per_day"] <= max_price
        ]

    if status:
        result = [
            desk for desk in result
            if desk["status"] == status
        ]

    return result

@app.get("/desks/{desk_id}")
def get_desk(desk_id: int):

    for desk in desks:
        if desk["id"] == desk_id:
            return desk

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )
    
@app.put("/desks/{desk_id}")
def update_desk(
    desk_id: int,
    desk_update: DeskUpdate
):

    desk = None

    for item in desks:
        if item["id"] == desk_id:
            desk = item
            break

    if not desk:
        raise HTTPException(
            status_code=404,
            detail="Desk not found"
        )

    for item in desks:
        if (
            item["desk_number"] == desk_update.desk_number
            and item["id"] != desk_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Desk number already exists"
            )

    desk["desk_number"] = desk_update.desk_number
    desk["zone"] = desk_update.zone
    desk["price_per_day"] = desk_update.price_per_day
    desk["status"] = desk_update.status

    return desk

@app.delete("/desks/{desk_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_desk(desk_id: int):

    for index, desk in enumerate(desks):
        if desk["id"] == desk_id:
            desks.pop(index)
            return Response(status_code=status.HTTP_204_NO_CONTENT)

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )
    
@app.post("/bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: BookingCreate):

    desk = None

    for item in desks:
        if item["id"] == booking.desk_id:
            desk = item
            break

    if not desk:
        raise HTTPException(
            status_code=404,
            detail="Desk not found"
        )

    if desk["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Desk is not available"
        )

    for item in bookings:
        if (
            item["desk_id"] == booking.desk_id
            and item["booking_date"] == booking.booking_date
        ):
            raise HTTPException(
                status_code=400,
                detail="Desk already booked for this date"
            )

    if bookings:
        new_id = max(item["id"] for item in bookings) + 1
    else:
        new_id = 1

    new_booking = {
        "id": new_id,
        "desk_id": booking.desk_id,
        "customer_name": booking.customer_name,
        "booking_date": booking.booking_date,
        "payment_status": booking.payment_status
    }

    bookings.append(new_booking)

    return new_booking

@app.get("/bookings")
def get_bookings():
    return bookings