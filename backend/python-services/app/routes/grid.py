"""Grid data routes"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import (
    GridDataCreate, GridDataUpdate, GridDataResponse, GridListResponse,
    GridFilterParams
)
from app.services.grid_service import GridService
from typing import List, Optional

router = APIRouter(prefix="/api/grid", tags=["grid"])


@router.get("/data", response_model=GridListResponse)
async def list_grid_data(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    Get grid data with filtering and pagination
    
    Parameters:
    - search: Search in name and description
    - category: Filter by category
    - status: Filter by status (active, inactive, archived)
    - sort_by: Sort by field (created_at, updated_at, value, name)
    - sort_order: Sort order (asc, desc)
    - page: Page number
    - page_size: Items per page
    """
    
    filters = GridFilterParams(
        search=search,
        category=category,
        status=status,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size
    )
    
    result = await GridService.list_grid_data(db, filters)
    
    return GridListResponse(
        data=[GridDataResponse.model_validate(item) for item in result["data"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"]
    )


@router.get("/data/{data_id}", response_model=GridDataResponse)
async def get_grid_data(
    data_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get single grid data item"""
    
    item = await GridService.get_grid_data(db, data_id)
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grid data not found"
        )
    
    return GridDataResponse.model_validate(item)


@router.post("/data", response_model=GridDataResponse, status_code=status.HTTP_201_CREATED)
async def create_grid_data(
    data: GridDataCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create new grid data"""
    
    item = await GridService.create_grid_data(db, data, user_id=1)
    
    return GridDataResponse.model_validate(item)


@router.put("/data/{data_id}", response_model=GridDataResponse)
async def update_grid_data(
    data_id: int,
    data: GridDataUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update grid data"""
    
    item = await GridService.update_grid_data(db, data_id, data, user_id=1)
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grid data not found"
        )
    
    return GridDataResponse.model_validate(item)


@router.delete("/data/{data_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_grid_data(
    data_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete grid data"""
    
    success = await GridService.delete_grid_data(db, data_id, user_id=1)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grid data not found"
        )


@router.get("/categories")
async def get_categories(db: AsyncSession = Depends(get_db)):
    """Get all unique categories"""
    
    categories = await GridService.get_categories(db)
    
    return {"categories": categories}


@router.get("/statistics")
async def get_statistics(db: AsyncSession = Depends(get_db)):
    """Get grid data statistics"""
    
    stats = await GridService.get_statistics(db)
    
    return stats
