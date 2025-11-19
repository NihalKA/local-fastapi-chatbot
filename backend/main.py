from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

app = FastAPI(title="Product Component API - Local Test")

# Add CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock data (simulating DynamoDB)
MOCK_DATA = {
    "products": [
        {
            "product_name": "ProductA",
            "version": "2.1.0",
            "components": [
                {"name": "ComponentX", "version": "1.5.0", "last_updated": "2024-11-15"},
                {"name": "ComponentY", "version": "2.0.1", "last_updated": "2024-11-10"}
            ]
        },
        {
            "product_name": "ProductB",
            "version": "3.0.0",
            "components": [
                {"name": "ComponentZ", "version": "1.2.3", "last_updated": "2024-11-12"},
                {"name": "ComponentW", "version": "0.9.5", "last_updated": "2024-11-08"}
            ]
        },
        {
            "product_name": "ProductC",
            "version": "1.8.2",
            "components": [
                {"name": "ComponentA", "version": "3.1.0", "last_updated": "2024-11-18"},
                {"name": "ComponentB", "version": "2.5.0", "last_updated": "2024-11-16"}
            ]
        }
    ]
}

# Pydantic models
class Component(BaseModel):
    name: str
    version: str
    last_updated: str

class Product(BaseModel):
    product_name: str
    version: str
    components: List[Component]

class ProductSummary(BaseModel):
    product_name: str
    version: str
    component_count: int

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Product Component API - Local Test",
        "version": "1.0.0",
        "endpoints": {
            "products": "/products",
            "product_detail": "/products/{product_name}",
            "components": "/products/{product_name}/components",
            "health": "/health"
        }
    }

# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "fastapi-local"
    }

# Get all products (summary)
@app.get("/products", response_model=List[ProductSummary])
async def get_all_products():
    """Get list of all products with basic info"""
    return [
        ProductSummary(
            product_name=p["product_name"],
            version=p["version"],
            component_count=len(p["components"])
        )
        for p in MOCK_DATA["products"]
    ]

# Get specific product with all details
@app.get("/products/{product_name}", response_model=Product)
async def get_product_detail(product_name: str):
    """Get detailed information about a specific product"""
    for product in MOCK_DATA["products"]:
        if product["product_name"].lower() == product_name.lower():
            return Product(**product)
    
    raise HTTPException(status_code=404, detail=f"Product '{product_name}' not found")

# Get components for a specific product
@app.get("/products/{product_name}/components", response_model=List[Component])
async def get_product_components(product_name: str):
    """Get all components for a specific product"""
    for product in MOCK_DATA["products"]:
        if product["product_name"].lower() == product_name.lower():
            return [Component(**comp) for comp in product["components"]]
    
    raise HTTPException(status_code=404, detail=f"Product '{product_name}' not found")

# Get all products with full details
@app.get("/products/full/all", response_model=List[Product])
async def get_all_products_full():
    """Get all products with complete component details"""
    return [Product(**p) for p in MOCK_DATA["products"]]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
