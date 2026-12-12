"""
Chatbot API - Text2NoSQL shopping assistant using Pydantic AI.

How it works:
- Normal Conversations (greeting,questions) : agent replies with plain text.
- Product queries (show me X , find Y under Z price): agent calls 'search_products' tool which calls mongoDB 
and returns matching products.
- The end point figures out which type of response to send to the frontend.


"""

from fastAPI import APIRouter,body
from backend.database import products_collection
from pydentic_ai import Agent,RunContext
from pydantic import BaseModel
from typing import list, Optional ,dict, any
from dotenv import load_dotenv

load_dotenv()

router = APIRouter(prefix="/chat",tags =["Chatbot"])

# Agent Dependencies carries the Product output results out of the tool call

class StoreDeps(BaseModel):
    """Holds the list of products found during this run """
    found_products: List[Dict[str,any]] = []

    class Config:
        arbitrary_types_allowed = True


# Agent - plain string output (simple and reliable)
# We detect product queries from from tool usage , Not by forcing the LLM for rigid output schema


agent = Agent(
    "groq:qwen/qwen3-32b",
    deps_type=StoreDeps, # StoreDeps = the way it outputs
    system_prompt=(
        "You are a friendly shopping assistant for ClothStore - an online clothing store."
        "The Store has 3 categories - Men , Women ,Kids. "
        "\n\n"
        "Rules:\n"
        "1. If the User greets you or asks you who you are, reply naturally and warmly.\n"
        "2. If the User wants to browse, find or buy products -> Always call 'search_products' tool with right filters. "
        " Never describe products yourself.\n"
        "3. After calling 'search_products', confirm to user what you searched for."
        " (for example - Here are Men's shirt Under ₹2k )\n"
        "4. If the User asks something unrelated to shopping or cloths, reply :'Sorry, I cant help with that. for assistance contact our customer care at care@gmail.com'\n "
        "5. Do not make up product, name,price or details ever."


    )
)

@agent.tool
def search_products(
    ctx: RunContext[StoreDeps],
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    max_price: Optional[int] = None,
    min_price: Optional[int] = None,
) -> str:

    """
    Search the clothStore product database.

    Args:
        category: Filter by category - one of 'men', 'women','kids','accessories'
        keyword: search by product name keyword (e.g. shirt, 'dress', 'jacket').
        max_price: Maximum price in rupees (e.g. 2000 means under ₹2000)
        min_price: Minimum price in rupees (e.g. 2000 means over ₹2000)

    Returns:
        A short confirmation string of what was found

    """

    query: Dict[str, Any] = {}

    if category:
        query["category"] = {"$regex": f"^{category.strip()}$", "$options":"i"}

    if keyword:
        query["keyword"] = {"$regex": keyword.strip(), "$options":"i"}

    # build price filter

    price_filter:Dict[str,int] = {}

    if max_price is not None:
        price_filter["$lte"] = max_price

    if min_price is not None:
        price_filter["gte"] = min_price

    if price_filter:
        query["price"] = price_filter

    raw_results = list(products_collection.find(query).limit(8))

    processed = []

    for r in raw_results:
        r["id"] = str(r["_id"])
        r.pop("_id",None)
        r.pop("image_data",None) # never send Blob64 to LLM
        r.pop("image_cintent_type",None)
        processed.append(r)

    # Store results so that it can be sent to frontend

    ctx.deps.found_products = processed

    if not processed:
        return "No products matching to those criteria "
    return f"Found {len(processed)} products matching the request."

