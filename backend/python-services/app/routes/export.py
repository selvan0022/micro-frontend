"""Export routes"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import ExportRequest, GridExportResponse, ExportStatusResponse
from app.services.export_service import ExportService
from app.services.grid_service import GridService
from app.schemas import GridFilterParams
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["export"])


@router.post("/grid")
async def export_grid_data(
    request: ExportRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Export grid data in specified format
    
    Supported formats:
    - csv: Comma-Separated Values
    - json: JSON Format
    - xml: XML Format
    - excel: Microsoft Excel (.xlsx)
    """
    
    try:
        # Build filters from request
        filters = GridFilterParams(
            search=request.filters.get("search") if request.filters else None,
            category=request.filters.get("category") if request.filters else None,
            status=request.filters.get("status") if request.filters else None,
            page=1,
            page_size=10000  # Get all data for export
        )
        
        # Get grid data
        result = await GridService.list_grid_data(db, filters)
        grid_data = result["data"]
        row_count = len(grid_data)
        
        # Validate format
        if request.format not in ["csv", "json", "xml", "excel"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported export format: {request.format}"
            )
        
        # Export based on format
        if request.format == "csv":
            file_content, rows = await ExportService.export_to_csv(db, grid_data, user_id=1)
            media_type = "text/csv"
            filename = f"grid_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        elif request.format == "json":
            file_content, rows = await ExportService.export_to_json(db, grid_data, user_id=1)
            media_type = "application/json"
            filename = f"grid_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        elif request.format == "xml":
            file_content, rows = await ExportService.export_to_xml(db, grid_data, user_id=1)
            media_type = "application/xml"
            filename = f"grid_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xml"
        
        elif request.format == "excel":
            file_content, rows = await ExportService.create_excel_export(db, grid_data, user_id=1)
            media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            filename = f"grid_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        # Log export
        await ExportService.log_export(
            db,
            user_id=1,
            export_format=request.format,
            file_name=filename,
            row_count=rows,
            file_size=file_content.getbuffer().nbytes,
            status="completed"
        )
        
        # Return file
        return StreamingResponse(
            iter([file_content.getvalue()]),
            media_type=media_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    
    except Exception as e:
        logger.error(f"Export failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}"
        )


@router.get("/formats")
async def get_export_formats():
    """Get available export formats"""
    
    formats = await ExportService.get_export_formats()
    
    return formats


@router.get("/status/{export_id}")
async def get_export_status(
    export_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get export status"""
    
    # Placeholder - in production would query database
    return ExportStatusResponse(
        export_id=export_id,
        status="completed",
        progress=100
    )
