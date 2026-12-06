"""
Pydentic Models for data validation and serialization
"""

from pydantic import BaseModel
from typing import Optional,List

class Product(BaseModel):
    """ Product Model for the store inventory """
    name: str
    description : str
    price: int
    category: str
    size: List[str] #m, #l, #s, #xl
    color: List[str] # red, blue, green
    image: str #url of the pics

class Order(BaseModel):
    """ Order placement Model """
    user_email: str
    product_name: str
    quantity: int

class CartItem(BaseModel):
    """ Shopping cart Item Model"""
    user_email:str
    product_name: str
    quantity:int

