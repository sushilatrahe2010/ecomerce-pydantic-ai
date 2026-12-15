from fastapi import FastAPI
from backend.routes import products, orders, cart, chatbot
import os
import uvicorn
import logfire

# initialize fastAPI
app = FastAPI()

# configure logfire for observability
logfire.configure(send_to_logfire='if-token-present')
logfire.instrument_fastapi(app)
logfire.instrument_pydantic()

# create upload folder to upload images
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.mkdir(UPLOAD_FOLDER)

app.include_router(products.router)
app.include_router(orders.router)
app.include_router(cart.router)
app.include_router(chatbot.router)

# serve uploaded files statically
from fastapi.staticfiles import StaticFiles
app.mount("/",StaticFiles(directory="Frontend",html=True), name="frontend")

if __name__ == "__main__":
    print("Starting server....")
    uvicorn.run(app,host="0.0.0.0", port=8000)