"""
Order Managerment routes from placing new orders
"""
from fastapi import APIRouter
from ..models import Order
from ..database import order_collection

router = APIRouter(prefix="/orders",tags=["Orders"])

@router.post("")
def place_order(order: Order):
    """
    Place a new order for a User
    """

    order_data = order.model_dump() if hasattr(order, "model_dump") else order.dict()
    order_collection.insert_one(order_data)
    return {"message": "Order placed successfully"}