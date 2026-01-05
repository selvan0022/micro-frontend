"""Export service"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models import GridExport, GridData
from app.config import settings
from io import BytesIO, StringIO
import csv
import json
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ExportService:
    """Export service for grid data"""

    @staticmethod
    async def export_to_csv(
        db: AsyncSession,
        grid_data: list,
        user_id: int
    ) -> tuple:
        """Export grid data to CSV"""
        
        try:
            output = StringIO()
            
            if not grid_data:
                return BytesIO(), 0
            
            # Get field names from first record
            if hasattr(grid_data[0], '__dict__'):
                fieldnames = [k for k in grid_data[0].__dict__.keys() if not k.startswith('_')]
            else:
                fieldnames = list(grid_data[0].keys())
            
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            
            # Write data
            for row in grid_data:
                if hasattr(row, '__dict__'):
                    row_dict = {k: v for k, v in row.__dict__.items() if not k.startswith('_')}
                else:
                    row_dict = row
                writer.writerow(row_dict)
            
            # Convert to bytes
            csv_bytes = BytesIO(output.getvalue().encode())
            csv_bytes.seek(0)
            
            return csv_bytes, len(grid_data)
        
        except Exception as e:
            logger.error(f"CSV export failed: {e}")
            raise

    @staticmethod
    async def export_to_json(
        db: AsyncSession,
        grid_data: list,
        user_id: int
    ) -> tuple:
        """Export grid data to JSON"""
        
        try:
            data_list = []
            
            for row in grid_data:
                if hasattr(row, '__dict__'):
                    row_dict = {
                        k: (v.isoformat() if isinstance(v, datetime) else v)
                        for k, v in row.__dict__.items()
                        if not k.startswith('_')
                    }
                else:
                    row_dict = row
                data_list.append(row_dict)
            
            json_str = json.dumps(data_list, indent=2, default=str)
            json_bytes = BytesIO(json_str.encode())
            json_bytes.seek(0)
            
            return json_bytes, len(grid_data)
        
        except Exception as e:
            logger.error(f"JSON export failed: {e}")
            raise

    @staticmethod
    async def export_to_xml(
        db: AsyncSession,
        grid_data: list,
        user_id: int
    ) -> tuple:
        """Export grid data to XML"""
        
        try:
            xml_lines = ['<?xml version="1.0" encoding="UTF-8"?>']
            xml_lines.append('<rows>')
            
            for row in grid_data:
                xml_lines.append('  <row>')
                
                if hasattr(row, '__dict__'):
                    row_dict = {k: v for k, v in row.__dict__.items() if not k.startswith('_')}
                else:
                    row_dict = row
                
                for key, value in row_dict.items():
                    if value is None:
                        xml_lines.append(f'    <{key} />')
                    else:
                        safe_value = str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                        xml_lines.append(f'    <{key}>{safe_value}</{key}>')
                
                xml_lines.append('  </row>')
            
            xml_lines.append('</rows>')
            
            xml_str = '\n'.join(xml_lines)
            xml_bytes = BytesIO(xml_str.encode())
            xml_bytes.seek(0)
            
            return xml_bytes, len(grid_data)
        
        except Exception as e:
            logger.error(f"XML export failed: {e}")
            raise

    @staticmethod
    async def create_excel_export(
        db: AsyncSession,
        grid_data: list,
        user_id: int
    ) -> tuple:
        """Export grid data to Excel (requires openpyxl)"""
        
        try:
            from openpyxl import Workbook
            from openpyxl.styles import PatternFill, Font, Alignment
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Grid Data"
            
            if not grid_data:
                return BytesIO(), 0
            
            # Get headers
            if hasattr(grid_data[0], '__dict__'):
                headers = [k for k in grid_data[0].__dict__.keys() if not k.startswith('_')]
            else:
                headers = list(grid_data[0].keys())
            
            # Write headers
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                cell.font = Font(bold=True, color="FFFFFF")
                cell.alignment = Alignment(horizontal="center")
            
            # Write data
            for row_idx, row in enumerate(grid_data, 2):
                if hasattr(row, '__dict__'):
                    row_dict = {k: v for k, v in row.__dict__.items() if not k.startswith('_')}
                else:
                    row_dict = row
                
                for col, header in enumerate(headers, 1):
                    value = row_dict.get(header)
                    if isinstance(value, datetime):
                        value = value.isoformat()
                    ws.cell(row=row_idx, column=col, value=value)
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
            
            # Save to bytes
            excel_bytes = BytesIO()
            wb.save(excel_bytes)
            excel_bytes.seek(0)
            
            return excel_bytes, len(grid_data)
        
        except ImportError:
            logger.error("openpyxl not installed. Install with: pip install openpyxl")
            raise
        except Exception as e:
            logger.error(f"Excel export failed: {e}")
            raise

    @staticmethod
    async def log_export(
        db: AsyncSession,
        user_id: int,
        export_format: str,
        file_name: str,
        row_count: int,
        file_size: int = None,
        status: str = "completed",
        error_message: str = None
    ):
        """Log export operation"""
        
        try:
            export_record = GridExport(
                user_id=user_id,
                export_format=export_format,
                file_name=file_name,
                file_size=file_size,
                status=status,
                row_count=row_count,
                error_message=error_message,
                completed_at=datetime.utcnow() if status == "completed" else None
            )
            db.add(export_record)
            await db.commit()
            await db.refresh(export_record)
            return export_record
        except Exception as e:
            logger.error(f"Failed to log export: {e}")
            return None

    @staticmethod
    async def get_export_formats():
        """Get available export formats"""
        return {
            "csv": "Comma-Separated Values",
            "json": "JSON Format",
            "xml": "XML Format",
            "excel": "Microsoft Excel"
        }
