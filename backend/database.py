""" 
Database configuration and MongoDB connection setup 

"""

from pymongo import Mongoclient
from dotenv import load_dotenv
import os

# Get MongoDB connection string from environment
load_dotenv(dotenv_path=os.path.join(os.getcwd(),".env"))

# Get MongoDB connection string from environment
MONGO_URI= os.getenv("MONGO_URI")

# Initialize MongoDB client and database
client = Mongoclient(MONGO_URI)
db = client["ecommerce_db"]

#collections
users_collections = db["users"]
products_collections = db["products"]
orders_collections = db["orders"]
cart_collections = db["cart"]
