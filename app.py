from fastapi import FastAPI, Query, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import json
from typing import Optional, List
from main import PropertyManager

app = FastAPI(title="Property API", version="1.0.0")

# ✅ CORS FIX
origins = [
    "*",  # allow all (quick fix)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def check_and_resync_background():
    """Background task to check and resync if needed."""
    try:
        manager = PropertyManager()
        if manager.check_and_resync_if_needed():
            print("Background: Starting resync process...")
            manager.fetch_total_properties()
            manager.fetch_all_pages()
            manager.save_properties_to_json()
            print("Background: Resync complete!")
    except Exception as e:
        print(f"Background: Error during resync: {e}")

# Load properties from JSON
def load_properties():
    """Load properties from JSON file."""
    try:
        with open("properties.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
    except FileNotFoundError:
        return {"metadata": {}, "properties": []}

def apply_filters(properties: List[dict], pricemin: Optional[float] = None, 
                  pricemax: Optional[float] = None, beds: Optional[int] = None,
                  bathrooms: Optional[int] = None, landpropertyonly: Optional[bool] = None) -> List[dict]:
    """Apply filters to properties list."""
    filtered = properties
    
    # Price filters
    if pricemin is not None:
        filtered = [p for p in filtered if float(p.get("CurrentPrice", 0) or 0) >= pricemin]
    
    if pricemax is not None:
        filtered = [p for p in filtered if float(p.get("CurrentPrice", 0) or 0) <= pricemax]
    
    # Beds filter
    if beds is not None:
        filtered = [p for p in filtered if int(float(p.get("BedsTotal", 0) or 0)) == beds]
    
    # Bathrooms filter
    if bathrooms is not None:
        filtered = [p for p in filtered if float(p.get("BathsTotal", 0) or 0) == bathrooms]
    
    # Land property only filter
    if landpropertyonly is not None:
        if landpropertyonly:
            filtered = [p for p in filtered if p.get("PropertyType") == "Land" or 
                       p.get("StandardFields", {}).get("PropertyType") == "Land"]
    
    return filtered

@app.get("/")
async def root(background_tasks: BackgroundTasks):
    """Root endpoint."""
    data = load_properties()
    # Add background task to check and resync if needed
    background_tasks.add_task(check_and_resync_background)
    
    return {
        "message": "Property API",
        "total_properties": data.get("metadata", {}).get("total_properties", 0),
        "last_synced": data.get("metadata", {}).get("last_synced"),
        "endpoints": {
            "/filtered": "Get filtered properties (query params: pricemin, pricemax, beds, bathrooms, landpropertyonly)",
            "/paginated": "Get paginated properties (query params: page, limit, pricemin, pricemax, beds, bathrooms, landpropertyonly)",
            "/all": "Get all properties without pagination"
        }
    }

@app.get("/filtered")
async def get_filtered(
    background_tasks: BackgroundTasks,
    pricemin: Optional[float] = Query(None, description="Minimum price"),
    pricemax: Optional[float] = Query(None, description="Maximum price"),
    beds: Optional[int] = Query(None, description="Number of bedrooms"),
    bathrooms: Optional[float] = Query(None, description="Number of bathrooms"),
    landpropertyonly: Optional[bool] = Query(None, description="Only land properties")
):
    """Get filtered properties."""
    data = load_properties()
    properties = data.get("properties", [])
    
    # Add background task to check and resync if needed
    background_tasks.add_task(check_and_resync_background)
    
    filtered_props = apply_filters(
        properties, 
        pricemin=pricemin, 
        pricemax=pricemax, 
        beds=beds, 
        bathrooms=bathrooms, 
        landpropertyonly=landpropertyonly
    )
    
    return {
        "count": len(filtered_props),
        "properties": filtered_props,
        "filters_applied": {
            "pricemin": pricemin,
            "pricemax": pricemax,
            "beds": beds,
            "bathrooms": bathrooms,
            "landpropertyonly": landpropertyonly
        }
    }

@app.get("/paginated")
async def get_paginated(
    background_tasks: BackgroundTasks,
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(10, ge=1, le=100, description="Items per page (default 10, max 100)"),
    pricemin: Optional[float] = Query(None, description="Minimum price"),
    pricemax: Optional[float] = Query(None, description="Maximum price"),
    beds: Optional[int] = Query(None, description="Number of bedrooms"),
    bathrooms: Optional[float] = Query(None, description="Number of bathrooms"),
    landpropertyonly: Optional[bool] = Query(None, description="Only land properties")
):
    """Get paginated properties with optional filters."""
    data = load_properties()
    properties = data.get("properties", [])
    
    # Add background task to check and resync if needed
    background_tasks.add_task(check_and_resync_background)
    
    # Apply filters first
    filtered_props = apply_filters(
        properties, 
        pricemin=pricemin, 
        pricemax=pricemax, 
        beds=beds, 
        bathrooms=bathrooms, 
        landpropertyonly=landpropertyonly
    )
    
    # Calculate pagination
    total_count = len(filtered_props)
    total_pages = (total_count + limit - 1) // limit
    
    # Validate page
    if page > total_pages and total_pages > 0:
        return {
            "error": f"Page {page} out of range. Total pages: {total_pages}",
            "total_count": total_count,
            "total_pages": total_pages,
            "current_page": page,
            "limit": limit,
            "properties": []
        }
    
    # Get page slice
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_props = filtered_props[start_idx:end_idx]
    
    return {
        "total_count": total_count,
        "total_pages": total_pages,
        "current_page": page,
        "limit": limit,
        "count": len(paginated_props),
        "filters_applied": {
            "pricemin": pricemin,
            "pricemax": pricemax,
            "beds": beds,
            "bathrooms": bathrooms,
            "landpropertyonly": landpropertyonly
        },
        "properties": paginated_props
    }

@app.get("/all")
async def get_all(
    background_tasks: BackgroundTasks,
    pricemin: Optional[float] = Query(None, description="Minimum price"),
    pricemax: Optional[float] = Query(None, description="Maximum price"),
    beds: Optional[int] = Query(None, description="Number of bedrooms"),
    bathrooms: Optional[float] = Query(None, description="Number of bathrooms"),
    landpropertyonly: Optional[bool] = Query(None, description="Only land properties")
):
    """Get all properties without pagination."""
    data = load_properties()
    properties = data.get("properties", [])
    metadata = data.get("metadata", {})
    
    # Add background task to check and resync if needed
    background_tasks.add_task(check_and_resync_background)
    
    filtered_props = apply_filters(
        properties, 
        pricemin=pricemin, 
        pricemax=pricemax, 
        beds=beds, 
        bathrooms=bathrooms, 
        landpropertyonly=landpropertyonly
    )
    
    return {
        "total_count": len(filtered_props),
        "metadata": metadata,
        "filters_applied": {
            "pricemin": pricemin,
            "pricemax": pricemax,
            "beds": beds,
            "bathrooms": bathrooms,
            "landpropertyonly": landpropertyonly
        },
        "properties": filtered_props
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
