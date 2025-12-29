from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI(title="Simple API", version="1.0.0")

# API Key for authentication
API_KEY = "your-secret-api-key-123"
api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Depends(api_key_header)):
    """Verify the API key"""
    if api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key"
        )
    return api_key

# Data model
class Item(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None
    price: float

# In-memory database
items_db: dict = {
    1: {"id": 1, "name": "Laptop", "description": "A powerful laptop", "price": 1200.00},
    2: {"id": 2, "name": "Mouse", "description": "Wireless mouse", "price": 25.00},
    3: {"id": 3, "name": "Keyboard", "description": "Mechanical keyboard", "price": 150.00}
}

# GET - Retrieve all items or a specific item by ID
@app.get("/items")
def get_items(skip: int = 0, limit: int = 10, api_key: str = Depends(verify_api_key)):
    """Get all items with pagination"""
    items_list = list(items_db.values())
    return {
        "total": len(items_list),
        "items": items_list[skip:skip + limit]
    }

@app.get("/items/{item_id}")
def get_item(item_id: int, api_key: str = Depends(verify_api_key)):
    """Get a specific item by ID"""
    if item_id not in items_db:
        return {"error": f"Item with ID {item_id} not found"}
    return items_db[item_id]

# POST - Create a new item
@app.post("/items")
def create_item(item: Item, api_key: str = Depends(verify_api_key)):
    """Create a new item"""
    new_id = max(items_db.keys()) + 1 if items_db else 1
    item.id = new_id
    items_db[new_id] = item.model_dump()
    return {
        "message": "Item created successfully",
        "item": items_db[new_id]
    }

# PUT - Update an existing item
@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item, api_key: str = Depends(verify_api_key)):
    """Update an existing item"""
    if item_id not in items_db:
        return {"error": f"Item with ID {item_id} not found"}
    
    item.id = item_id
    items_db[item_id] = item.model_dump()
    return {
        "message": "Item updated successfully",
        "item": items_db[item_id]
    }

# DELETE - Delete an item
@app.delete("/items/{item_id}")
def delete_item(item_id: int, api_key: str = Depends(verify_api_key)):
    """Delete an item by ID"""
    if item_id not in items_db:
        return {"error": f"Item with ID {item_id} not found"}
    
    deleted_item = items_db.pop(item_id)
    return {
        "message": "Item deleted successfully",
        "item": deleted_item
    }

# Root endpoint
@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "Welcome to Simple API",
        "endpoints": {
            "GET /items": "Get all items",
            "GET /items/{id}": "Get specific item",
            "POST /items": "Create new item",
            "PUT /items/{id}": "Update item",
            "DELETE /items/{id}": "Delete item"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
