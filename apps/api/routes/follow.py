"""Follow / Unfollow brand routes – /api/customers/{id}/follow/{brand}"""

from fastapi import APIRouter, HTTPException
from bson import ObjectId
from bson.errors import InvalidId

from apps.api.repositories import CustomerRepository

router = APIRouter(tags=["Follow"])


def _customer_oid(customer_id: str) -> ObjectId:
    try:
        return ObjectId(customer_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid customer_id.")


@router.post(
    "/api/customers/{customer_id}/follow/{brand_id}",
    summary="Follow a brand",
)
async def follow_brand(customer_id: str, brand_id: str):
    oid = _customer_oid(customer_id)
    repo = CustomerRepository()
    customer = await repo.find_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")
    modified = await repo.follow_brand(oid, brand_id)
    if modified == 0:
        return {"message": "Already following."}
    return {"message": f"Following brand {brand_id}."}


@router.delete(
    "/api/customers/{customer_id}/unfollow/{brand_id}",
    summary="Unfollow a brand",
)
async def unfollow_brand(customer_id: str, brand_id: str):
    oid = _customer_oid(customer_id)
    repo = CustomerRepository()
    customer = await repo.find_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")
    modified = await repo.unfollow_brand(oid, brand_id)
    if modified == 0:
        return {"message": "Not following."}
    return {"message": f"Unfollowed brand {brand_id}."}


@router.get(
    "/api/customers/{customer_id}/is-following/{brand_id}",
    summary="Check if customer follows a brand",
)
async def is_following(customer_id: str, brand_id: str):
    oid = _customer_oid(customer_id)
    repo = CustomerRepository()
    customer = await repo.find_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return {"isFollowing": brand_id in customer.get("following_brands", [])}


@router.get(
    "/api/customers/{customer_id}/following",
    summary="List brands a customer follows",
)
async def get_following(customer_id: str):
    _customer_oid(customer_id)  # validate
    repo = CustomerRepository()
    customer = await repo.find_by_id(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found.")
    return {"followingBrands": customer.get("following_brands", [])}
