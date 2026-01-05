# Export Strategy & Implementation

## Export Architecture

```
┌──────────────────────────────────────────────────┐
│            Grid Component (Frontend)             │
│  User selects "Export" → chooses format         │
└──────────────────┬───────────────────────────────┘
                   │
                   ↓ REST API
    ┌──────────────────────────────────────┐
    │      API Gateway / Load Balancer     │
    │      Routes based on format          │
    └──────┬──────────────────────┬────────┘
           │                      │
           ↓ (Excel/CSV/XML)      ↓ (PDF, large files)
    ┌────────────────┐      ┌─────────────────┐
    │  Java Service  │      │ Python Service  │
    │  (Spring)      │      │ (FastAPI)       │
    └────────┬───────┘      └────────┬────────┘
             │                       │
             ↓                       ↓
    ┌───────────────────────────────────────┐
    │     Database & Data Processing        │
    │     - Format Transformation           │
    │     - Styling & Formatting            │
    │     - Compression (optional)          │
    └───────────────┬───────────────────────┘
                    │
                    ↓
    ┌───────────────────────────────────────┐
    │    File System / Object Storage       │
    │    (Temp or Permanent Storage)        │
    └───────────────┬───────────────────────┘
                    │
                    ↓
    ┌───────────────────────────────────────┐
    │  Download Link / Direct Stream        │
    │  Return to Frontend                   │
    └───────────────┬───────────────────────┘
                    │
                    ↓ Download
    ┌────────────────────────────────────────┐
    │  File Downloaded to User Machine      │
    └────────────────────────────────────────┘
```

## Export Formats

### 1. Excel Export (.xlsx)

**Backend (Java)**:

```java
// GridExportService.java
import org.apache.poi.ss.usermodel.*;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;
import java.io.ByteArrayOutputStream;

@Service
public class GridExportService {
    
    public ByteArrayOutputStream exportToExcel(GridExportRequest request) throws IOException {
        Workbook workbook = new XSSFWorkbook();
        Sheet sheet = workbook.createSheet("Data");
        
        // Create header row
        Row headerRow = sheet.createRow(0);
        for (int i = 0; i < request.getColumns().size(); i++) {
            GridColumn col = request.getColumns().get(i);
            Cell cell = headerRow.createCell(i);
            cell.setCellValue(col.getName());
            
            // Style header
            CellStyle headerStyle = workbook.createCellStyle();
            headerStyle.setFillForegroundColor(IndexedColors.LIGHT_BLUE.getIndex());
            headerStyle.setFillPattern(FillPatternType.SOLID_FOREGROUND);
            Font font = workbook.createFont();
            font.setBold(true);
            headerStyle.setFont(font);
            cell.setCellStyle(headerStyle);
        }
        
        // Add data rows
        int rowNum = 1;
        for (GridRow dataRow : request.getData()) {
            Row row = sheet.createRow(rowNum++);
            for (int i = 0; i < request.getColumns().size(); i++) {
                GridColumn col = request.getColumns().get(i);
                Cell cell = row.createCell(i);
                Object value = dataRow.get(col.getId());
                
                // Set cell value based on data type
                if (value != null) {
                    if (col.getDataType().equals("number")) {
                        cell.setCellValue(Double.parseDouble(value.toString()));
                    } else if (col.getDataType().equals("date")) {
                        cell.setCellValue((Date) value);
                    } else {
                        cell.setCellValue(value.toString());
                    }
                }
            }
        }
        
        // Auto-size columns
        for (int i = 0; i < request.getColumns().size(); i++) {
            sheet.autoSizeColumn(i);
        }
        
        // Write to byte array
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        workbook.write(baos);
        workbook.close();
        
        return baos;
    }
}

// Controller
@RestController
@RequestMapping("/api/export")
public class ExportController {
    
    @PostMapping("/excel")
    public ResponseEntity<byte[]> exportExcel(@RequestBody GridExportRequest request) throws IOException {
        ByteArrayOutputStream baos = exportService.exportToExcel(request);
        
        return ResponseEntity.ok()
            .header("Content-Disposition", "attachment; filename=export.xlsx")
            .header("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            .body(baos.toByteArray());
    }
}
```

### 2. CSV Export (.csv)

**Backend (Java or Python)**:

```java
// Java version
public void exportToCSV(GridExportRequest request, OutputStream output) throws IOException {
    try (CSVPrinter printer = new CSVPrinter(new OutputStreamWriter(output), CSVFormat.DEFAULT)) {
        
        // Write header
        List<String> headers = request.getColumns()
            .stream()
            .map(GridColumn::getName)
            .collect(Collectors.toList());
        printer.printRecord(headers);
        
        // Write data
        for (GridRow row : request.getData()) {
            List<String> values = new ArrayList<>();
            for (GridColumn col : request.getColumns()) {
                Object value = row.get(col.getId());
                values.add(value != null ? value.toString() : "");
            }
            printer.printRecord(values);
        }
    }
}
```

**Python version**:

```python
# FastAPI export service
import csv
from io import StringIO
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

router = APIRouter()

@router.post("/csv")
async def export_csv(request: GridExportRequest):
    """Export grid data to CSV format"""
    
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=[col['id'] for col in request.columns])
    
    # Write headers
    writer.writerow({col['id']: col['name'] for col in request.columns})
    
    # Write data
    writer.writerows(request.data)
    
    output.seek(0)
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=export.csv"}
    )
```

### 3. PDF Export (.pdf - Landscape)

**Python Backend (FastAPI)**:

```python
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from io import BytesIO
from datetime import datetime

@router.post("/pdf")
async def export_pdf(request: GridExportRequest):
    """Export grid data to PDF (Landscape orientation)"""
    
    buffer = BytesIO()
    
    # Create PDF with landscape orientation
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    # Prepare table data
    data = []
    
    # Add header row with column names
    header_row = [col['name'] for col in request.columns]
    data.append(header_row)
    
    # Add data rows
    for row in request.data:
        row_data = [
            str(row.get(col['id'], '')) 
            for col in request.columns
        ]
        data.append(row_data)
    
    # Create table
    table = Table(data, repeatRows=1)  # Repeat header on each page
    
    # Style the table
    table_style = TableStyle([
        # Header styling
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4472C4')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Data row styling
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ])
    
    table.setStyle(table_style)
    
    # Build PDF
    story = [
        Paragraph(f"Grid Export - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                  getSampleStyleSheet()['Heading1']),
        table
    ]
    
    doc.build(story)
    buffer.seek(0)
    
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=export.pdf"}
    )
```

### 4. XML Export (.xml)

**Python Backend**:

```python
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

@router.post("/xml")
async def export_xml(request: GridExportRequest):
    """Export grid data to XML format"""
    
    root = Element('gridData')
    root.set('timestamp', datetime.now().isoformat())
    root.set('totalRecords', str(len(request.data)))
    
    # Add metadata
    metadata = SubElement(root, 'metadata')
    columns_elem = SubElement(metadata, 'columns')
    
    for col in request.columns:
        col_elem = SubElement(columns_elem, 'column')
        col_elem.set('id', col['id'])
        col_elem.set('name', col['name'])
        col_elem.set('dataType', col['dataType'])
    
    # Add data rows
    rows_elem = SubElement(root, 'rows')
    
    for row in request.data:
        row_elem = SubElement(rows_elem, 'row')
        row_elem.set('id', str(row.get('id', '')))
        
        for col in request.columns:
            cell_elem = SubElement(row_elem, col['id'])
            value = row.get(col['id'], '')
            cell_elem.text = str(value) if value is not None else ''
    
    # Pretty print XML
    xml_string = minidom.parseString(tostring(root)).toprettyxml(indent="  ")
    
    return StreamingResponse(
        iter([xml_string]),
        media_type="application/xml",
        headers={"Content-Disposition": "attachment; filename=export.xml"}
    )
```

## Async Export Strategy

For large exports (> 10,000 records):

```python
# FastAPI async export with task queue
from celery import Celery
import asyncio

celery_app = Celery('tasks', broker='redis://localhost:6379')

@router.post("/export-async")
async def export_async(request: GridExportRequest):
    """Initiate async export and return job ID"""
    
    # Create export job
    job = ExportJob.create(
        format=request.format,
        columns=request.columns,
        filters=request.filters,
        created_by=current_user.id,
        status='PENDING'
    )
    
    # Queue async task
    task = celery_app.send_task(
        'export_task',
        args=[job.id, request.format, request.data]
    )
    
    return {
        'jobId': str(job.id),
        'taskId': task.id,
        'status': 'PENDING',
        'pollUrl': f'/api/export/status/{job.id}'
    }

@celery_app.task(name='export_task')
def export_task(job_id, export_format, data):
    """Async task to process export"""
    try:
        job = ExportJob.get(job_id)
        job.status = 'PROCESSING'
        job.save()
        
        # Generate file based on format
        if export_format == 'excel':
            file_path = generate_excel(data, job_id)
        elif export_format == 'pdf':
            file_path = generate_pdf(data, job_id)
        elif export_format == 'csv':
            file_path = generate_csv(data, job_id)
        elif export_format == 'xml':
            file_path = generate_xml(data, job_id)
        
        job.status = 'COMPLETED'
        job.file_path = file_path
        job.download_url = f'/api/export/download/{job_id}'
        job.save()
        
    except Exception as e:
        job.status = 'FAILED'
        job.error_message = str(e)
        job.save()

@router.get("/export/status/{job_id}")
async def check_export_status(job_id: str):
    """Check status of async export"""
    job = ExportJob.get(job_id)
    
    return {
        'jobId': job_id,
        'status': job.status,
        'progress': job.progress,
        'downloadUrl': job.download_url if job.status == 'COMPLETED' else None,
        'error': job.error_message if job.status == 'FAILED' else None
    }

@router.get("/export/download/{job_id}")
async def download_export(job_id: str):
    """Download completed export file"""
    job = ExportJob.get(job_id)
    
    if job.status != 'COMPLETED':
        raise HTTPException(status_code=400, detail="Export not ready")
    
    return FileResponse(
        job.file_path,
        media_type="application/octet-stream",
        filename=f"export-{job_id}.{job.format}"
    )
```

## Export Configuration

```yaml
export:
  maxRecordsSync: 10000      # Max records for sync export
  maxRecordsAsync: 1000000   # Max records for async export
  timeoutSeconds: 300        # Export timeout
  
  formats:
    excel:
      enabled: true
      maxRecords: 100000
      compression: true
      styles: true
    
    csv:
      enabled: true
      maxRecords: 500000
      delimiter: ","
      encoding: "UTF-8"
    
    pdf:
      enabled: true
      maxRecords: 10000
      orientation: "landscape"
      pageSize: "A4"
      includeTimestamp: true
    
    xml:
      enabled: true
      maxRecords: 100000
      prettyPrint: true
  
  storage:
    type: "filesystem"      # or "s3", "azure"
    path: "/exports"
    cleanup:
      enabled: true
      retentionDays: 7
      intervalHours: 24
```

## Frontend Integration

```typescript
// src/hooks/useExport.ts
export function useExport() {
  const { gridData, selectedRows, columns, config } = useGridContext();
  const [exportStatus, setExportStatus] = useState<'idle' | 'loading' | 'success' | 'error'>('idle');

  const handleExport = async (format: 'excel' | 'csv' | 'pdf' | 'xml') => {
    setExportStatus('loading');
    
    try {
      const dataToExport = selectedRows.length > 0 ? selectedRows : gridData;
      
      // Check if async is needed
      if (dataToExport.length > config.export.maxRecordsSync) {
        // Use async export
        const response = await fetch('/api/export-async', {
          method: 'POST',
          body: JSON.stringify({
            format,
            data: dataToExport,
            columns,
            filters: currentFilters
          })
        });
        
        const { jobId, pollUrl } = await response.json();
        
        // Poll for completion
        pollExportStatus(jobId, pollUrl);
      } else {
        // Use sync export
        const response = await fetch(`/api/export/${format}`, {
          method: 'POST',
          body: JSON.stringify({
            data: dataToExport,
            columns,
            filters: currentFilters
          })
        });
        
        const blob = await response.blob();
        downloadFile(blob, `export.${format}`);
        setExportStatus('success');
      }
    } catch (error) {
      console.error('Export failed:', error);
      setExportStatus('error');
    }
  };

  const pollExportStatus = async (jobId: string, pollUrl: string) => {
    const maxAttempts = 60; // 10 minutes with 10-second intervals
    let attempts = 0;
    
    const poll = async () => {
      if (attempts >= maxAttempts) {
        setExportStatus('error');
        return;
      }
      
      const response = await fetch(pollUrl);
      const { status, downloadUrl, error } = await response.json();
      
      if (status === 'COMPLETED') {
        // Download file
        window.location.href = downloadUrl;
        setExportStatus('success');
      } else if (status === 'FAILED') {
        setExportStatus('error');
      } else {
        // Continue polling
        attempts++;
        setTimeout(poll, 10000); // Poll every 10 seconds
      }
    };
    
    poll();
  };

  return { handleExport, exportStatus };
}

// Export Button UI
<ExportMenu>
  <button onClick={() => handleExport('excel')}>
    📊 Export to Excel
  </button>
  <button onClick={() => handleExport('csv')}>
    📋 Export to CSV
  </button>
  <button onClick={() => handleExport('pdf')}>
    📄 Export to PDF
  </button>
  <button onClick={() => handleExport('xml')}>
    </>Export to XML
  </button>
</ExportMenu>
```

## Database Schema for Export Jobs

```sql
CREATE TABLE export_jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  format VARCHAR(50) NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'PENDING', -- PENDING, PROCESSING, COMPLETED, FAILED
  progress INT DEFAULT 0,
  file_path VARCHAR(500),
  download_url VARCHAR(500),
  error_message TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP + INTERVAL '7 days'
);
```

## Best Practices

1. **Stream large exports** - Don't load entire dataset into memory
2. **Compression** - Gzip large files before download
3. **Async for large datasets** - Use task queues (Celery/RabbitMQ)
4. **Progress tracking** - Inform user of export progress
5. **Cleanup exports** - Automatically delete old export files
6. **Format validation** - Ensure data integrity in output
7. **Error handling** - Graceful failures with user feedback
8. **Rate limiting** - Prevent export abuse
9. **Audit trail** - Log all exports for compliance
10. **User feedback** - Toast/notification on completion
