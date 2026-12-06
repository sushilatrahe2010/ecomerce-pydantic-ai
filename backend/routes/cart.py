""" Shopping cart routes for adding and retriving products"""

from fastAPI import APIRouter
from ..models import CartItem
from ..database import cart_collections

router = APIRouter(prefix="/cart",tags=["Cart"])

@router.post("/add")
def add_to_cart(item: CartItem):
    """ Add an item to users shopping cart"""
    item_data = item.model_dump() if hasattr(item,"model_dump") else item.dict()
    cart_collection.insert_one(item_data)
    return {"message":"Item added to the Cart"}

@router.get("/{user_email}")
def get_cart(user_email: str):
    """
    Get all shopping cart items for a specific User
    """
    items = list(cart_collection.find({"user_email":user_email}, {"_id":0}))
    return items

@router.delete("/{user_email}")
def clear_cart(user_email: str):
    """
    clear all shopping cart items
    """
    cart_collection.delete_many({"user_email":user_email})
    return {"message":"cart cleared successfully"}