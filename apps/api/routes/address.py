"""Shipping address routes – /api/customers/save-customer-address"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from apps.api.repositories import CustomerRepository
from packages.utils.serializers import objectid_to_str

router = APIRouter(tags=["Address"])


class ShippingAddress(BaseModel):
    email: str
    phone_number: str
    full_name: str
    address: str
    city: str
    zip_code: str


class AddressRequest(BaseModel):
    uid: str
    shipping_address: ShippingAddress


@router.post(
    "/api/customers/save-customer-address",
    status_code=status.HTTP_200_OK,
    summary="Save or update shipping address",
)
async def save_customer_address(payload: AddressRequest):
    repo = CustomerRepository()
    customer = await repo.get_by_uid(payload.uid)
    if not customer:
        raise HTTPException(status_code=404, detail="User not found.")

    updated = await repo.save_address(payload.uid, payload.shipping_address.model_dump())
    return objectid_to_str(updated)


@router.get(
    "/api/customers/{uid}",
    status_code=status.HTTP_200_OK,
    summary="Get full customer document",
)
async def get_customer_by_uid(uid: str):
    repo = CustomerRepository()
    customer = await repo.get_by_uid(uid)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return objectid_to_str(customer)
