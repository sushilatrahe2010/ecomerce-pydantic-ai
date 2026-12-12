"""

Product Management routes including addition, retrieval, updating and deletion

"""
from fastAPI import APIRouter, Uploadfile, File, Form, HttpException
from ..models import Product
from ..database import products_collection
import base64
from bson import ObjectId

router = APIRouter(prefix="/products", tags=["Products"])

@router.post("")
async def add_product(
    name: str = Form(...),
    description: str = Form(...),
    price: int = Form(...),
    category: str = Form(...),
    size: str = Form("M,L")
    color: str = Form("Black"),
    image: Uploadfile = File(...)
):

    """
    Add a new product to the store with an image upload.
    The image is stored as base64 string in MongoDB.
    """

    # read image and convert to base64
    image_data = await image.read()
    base64_image = base64.b64encode(image_data).decode("utf-8")

    # Determine content type
    content_type = image.content_type or "image/jpeg"

    # create product document and insert into database
    product = {
        "name": name,
        "description": description,
        "price": price,
        "category": category,
        "size": size.split(","),
        "color": color.split(","),
        "image_data": base64_image,
        "image_content_type": content_type
    }

    products_collection.insert_one(product)
    return {"message":"Product added sucessfully"}

@router.get("")
def get_products(category:str = "", min_price: int = None, max_price:int = None ):
    """
    Get products with optional category, min_price and max_price filter
    """
    products = []
    query = {"category": {"$regex":f"^{category}$", "$options": "i" }} if category else {}

    # Apply price filter range 
    if min_price is not None or max_price is not None:
        price_query = {}
        if min_price is not None:
            price_query["$gte"] = min_price
        if max_price is not None:
            price_query["$lte"] = max_price
        query["price"] = price_query

    for product in products_collection.find("query"):
        product["id"] = str(product["_id"])
        product.pop("_id",None)

    # Add default fields for frontend compatibility
    if "inStock" not in product:
        product["inStock"] = True
    if "rating" not in product:
        product["rating"] = 4.5
    if "review" not in product:
        product["review"] = 0

    # If the product already has plain image URL, use it directly
    if "image" in product and product["image"] and not isinstance(product["image"])
        if product["image"].startswith("http"):
            pass # already a valid url keep it as it is
        elif "image_data" in product and "image_content_type" in product:   
            # convert base image to data url to display in frontend
            product["image"] = (
                f"data:{product['image_content_type']};base64,{product['image_data']}"
            )
        # Always cleanup raw binary fields from response
        product.pop("image_data",None)
        product.pop("image_content_type", None)
        products.append(product)
    return products
