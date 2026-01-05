# Python FastAPI Service Example
# export_service.py

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging
from io import BytesIO, StringIO
import csv
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["export"])

# Request/Response Models
class GridExportRequest(BaseModel):
    format: str  # excel, csv, pdf, xml
    data: List[dict]
    columns: List[dict]
    filters: Optional[List[dict]] = None

class ExportResponse(BaseModel):
    jobId: str
    status: str
    downloadUrl: Optional[str] = None

# Export Service
class ExportService:
    """Handle grid data export in multiple formats"""
    
    @staticmethod
    async def export_to_csv(data: List[dict], columns: List[dict]) -> StringIO:
        """Export data to CSV format"""
        logger.info("Exporting to CSV format")
        
        output = StringIO()
        fieldnames = [col['id'] for col in columns]
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        
        # Write header
        writer.writerow({col['id']: col['name'] for col in columns})
        
        # Write data rows
        writer.writerows(data)
        
        output.seek(0)
        return output
    
    @staticmethod
    async def export_to_pdf(data: List[dict], columns: List[dict]) -> BytesIO:
        """Export data to PDF format (landscape orientation)"""
        logger.info("Exporting to PDF format")
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(letter),
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=0.5*inch,
            bottomMargin=0.5*inch
        )
        
        # Prepare table data
        table_data = []
        
        # Add headers
        headers = [col['name'] for col in columns]
        table_data.append(headers)
        
        # Add data rows
        for row in data:
            row_data = [str(row.get(col['id'], '')) for col in columns]
            table_data.append(row_data)
        
        # Create table
        table = Table(table_data, repeatRows=1)
        
        # Style table
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ])
        
        table.setStyle(style)
        doc.build([table])
        
        buffer.seek(0)
        return buffer
    
    @staticmethod
    async def export_to_xml(data: List[dict], columns: List[dict]) -> StringIO:
        """Export data to XML format"""
        logger.info("Exporting to XML format")
        
        from xml.etree.ElementTree import Element, SubElement, tostring
        from xml.dom import minidom
        
        root = Element('gridData')
        root.set('timestamp', datetime.now().isoformat())
        root.set('totalRecords', str(len(data)))
        
        # Add metadata
        metadata = SubElement(root, 'metadata')
        columns_elem = SubElement(metadata, 'columns')
        
        for col in columns:
            col_elem = SubElement(columns_elem, 'column')
            col_elem.set('id', col['id'])
            col_elem.set('name', col['name'])
            col_elem.set('dataType', col.get('dataType', 'string'))
        
        # Add data
        rows_elem = SubElement(root, 'rows')
        for row in data:
            row_elem = SubElement(rows_elem, 'row')
            row_elem.set('id', str(row.get('id', '')))
            
            for col in columns:
                cell_elem = SubElement(row_elem, col['id'])
                value = row.get(col['id'], '')
                cell_elem.text = str(value) if value is not None else ''
        
        # Pretty print
        xml_string = minidom.parseString(tostring(root)).toprettyxml(indent="  ")
        
        output = StringIO(xml_string)
        output.seek(0)
        return output

# API Routes
export_service = ExportService()

@router.post("/excel")
async def export_excel(request: GridExportRequest):
    """Export grid data to Excel format"""
    try:
        logger.info(f"Export request - format: excel, rows: {len(request.data)}")
        
        # For large exports, use async processing
        if len(request.data) > 10000:
            # Queue async task
            job_id = create_async_export_job("excel", request)
            return ExportResponse(
                jobId=job_id,
                status="PROCESSING",
                downloadUrl=f"/api/export/download/{job_id}"
            )
        
        # For small exports, return directly
        # Using openpyxl library
        from openpyxl import Workbook
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Data"
        
        # Write headers
        for idx, col in enumerate(request.columns, 1):
            ws.cell(row=1, column=idx, value=col['name'])
        
        # Write data
        for row_idx, row in enumerate(request.data, 2):
            for col_idx, col in enumerate(request.columns, 1):
                value = row.get(col['id'], '')
                ws.cell(row=row_idx, column=col_idx, value=value)
        
        # Save to bytes
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        
        return buffer.getvalue()
        
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Export failed")

@router.post("/csv")
async def export_csv(request: GridExportRequest):
    """Export grid data to CSV format"""
    try:
        logger.info(f"Export request - format: csv, rows: {len(request.data)}")
        
        output = await export_service.export_to_csv(request.data, request.columns)
        return output.getvalue()
        
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Export failed")

@router.post("/pdf")
async def export_pdf(request: GridExportRequest):
    """Export grid data to PDF format (landscape)"""
    try:
        logger.info(f"Export request - format: pdf, rows: {len(request.data)}")
        
        buffer = await export_service.export_to_pdf(request.data, request.columns)
        return buffer.getvalue()
        
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Export failed")

@router.post("/xml")
async def export_xml(request: GridExportRequest):
    """Export grid data to XML format"""
    try:
        logger.info(f"Export request - format: xml, rows: {len(request.data)}")
        
        output = await export_service.export_to_xml(request.data, request.columns)
        return output.getvalue()
        
    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Export failed")

# Async export (for large datasets)
def create_async_export_job(format: str, request: GridExportRequest) -> str:
    """Create async export job and return job ID"""
    # Implementation would queue to Celery/RabbitMQ
    import uuid
    job_id = str(uuid.uuid4())
    # Queue the job
    # celery_app.send_task('export_task', args=[job_id, format, request.dict()])
    return job_id
