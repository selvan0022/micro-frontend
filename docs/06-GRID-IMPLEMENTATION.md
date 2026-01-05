# Grid Implementation Strategy

## Grid Features Overview

The grid is a central component supporting advanced data manipulation:

```
┌─────────────────────────────────────────────────────────────┐
│                     GRID COMPONENT                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Column Header                                        │  │
│  │ ├─ Column Visibility Control (Checkbox)             │  │
│  │ ├─ Filter Icon (opens filter panel)                 │  │
│  │ ├─ Sort (click to sort, arrows)                     │  │
│  │ ├─ Group Control (drag to group)                    │  │
│  │ └─ Frozen Column Indicator                          │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Filter Panel (Expandable)                           │  │
│  │ ├─ Filter by Text/Number/Date/Select               │  │
│  │ ├─ Multiple filter operators                        │  │
│  │ ├─ AND/OR logic                                     │  │
│  │ └─ Apply/Reset buttons                              │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Group Headers (if grouped)                          │  │
│  │ ├─ Group Name with row count                        │  │
│  │ ├─ Group Header Filter                              │  │
│  │ ├─ Collapse/Expand group                            │  │
│  │ └─ Group Summary (count, sum, etc)                  │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
│  ┌────────────┬─────────────┬──────────┐                   │
│  │ Frozen Col │ Scrollable  │ Frozen   │                   │
│  │ (Checkbox) │ Columns     │ Right    │                   │
│  ├────────────┼─────────────┼──────────┤                   │
│  │ ☑ Row1     │ Data Row 1  │ Actions  │                   │
│  │ ☑ Row2     │ Data Row 2  │ Actions  │                   │
│  │ ☑ Row3     │ Data Row 3  │ Actions  │                   │
│  │ ☐ Row4     │ Data Row 4  │ Actions  │                   │
│  └────────────┴─────────────┴──────────┘                   │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ Pagination & Info                                   │  │
│  │ Showing 1-50 of 5000 records                         │  │
│  │ [< Previous] [1] [2] [3] ... [Next >]              │  │
│  │ Rows per page: [50 ▼]                              │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Architecture

### Component Structure

```typescript
// src/components/Grid/index.tsx
export interface GridProps {
  columns: GridColumn[];
  data: GridRow[];
  config: GridConfig;
  onDataChange?: (data: GridRow[]) => void;
  onExport?: (format: ExportFormat) => void;
  onFilterChange?: (filters: FilterConfig) => void;
}

export interface GridColumn {
  id: string;
  name: string;
  dataType: 'string' | 'number' | 'date' | 'boolean' | 'select';
  width?: number;
  visible: boolean;
  filterable: boolean;
  sortable: boolean;
  groupable: boolean;
  frozen: boolean;
  format?: string; // e.g., 'currency', 'date-short'
  validators?: ((value: any) => boolean)[];
  customRender?: (value: any, row: GridRow) => React.ReactNode;
}

export interface GridRow {
  id: string;
  [key: string]: any;
}

export interface GridConfig {
  pagination: {
    enabled: boolean;
    pageSize: number;
    currentPage: number;
  };
  virtualization: {
    enabled: boolean;
    itemSize: number;
  };
  selection: {
    enabled: boolean;
    multiSelect: boolean;
    checkboxSelection: boolean;
  };
  grouping: {
    enabled: boolean;
    fields: string[];
    summary?: 'count' | 'sum' | 'avg';
  };
  filtering: {
    enabled: boolean;
    advanced: boolean;
    operators: FilterOperator[];
  };
}
```

## Key Features Implementation

### 1. Column Visibility (Checkbox)

```typescript
// src/hooks/useColumnVisibility.ts
export function useColumnVisibility() {
  const [visibleColumns, setVisibleColumns] = useState<Set<string>>(
    new Set(initialColumns.filter(c => c.visible).map(c => c.id))
  );

  const toggleColumnVisibility = (columnId: string) => {
    setVisibleColumns(prev => {
      const updated = new Set(prev);
      if (updated.has(columnId)) {
        updated.delete(columnId);
      } else {
        updated.add(columnId);
      }
      // Persist to localStorage
      localStorage.setItem('gridColumnVisibility', JSON.stringify([...updated]));
      return updated;
    });
  };

  return { visibleColumns, toggleColumnVisibility };
}

// UI Component
function ColumnVisibilityControl({ columns, onToggle }: Props) {
  return (
    <div className="column-visibility">
      {columns.map(col => (
        <label key={col.id}>
          <input
            type="checkbox"
            checked={visibleColumns.has(col.id)}
            onChange={() => onToggle(col.id)}
          />
          {col.name}
        </label>
      ))}
    </div>
  );
}
```

### 2. Column-Level Filtering

```typescript
// src/hooks/useGridFiltering.ts
export interface FilterCondition {
  columnId: string;
  operator: 'equals' | 'contains' | 'startsWith' | 'greaterThan' | 'lessThan' | 'between' | 'in';
  value: any;
  logic?: 'AND' | 'OR';
}

export function useGridFiltering(data: GridRow[]) {
  const [filters, setFilters] = useState<FilterCondition[]>([]);

  const applyFilters = (data: GridRow[], filters: FilterCondition[]) => {
    return data.filter(row => {
      let result = true;
      filters.forEach((filter, index) => {
        const logic = filter.logic || (index === 0 ? true : true); // AND by default
        const conditionMet = evaluateFilter(row[filter.columnId], filter);
        
        if (index === 0) result = conditionMet;
        else result = logic === 'AND' ? result && conditionMet : result || conditionMet;
      });
      return result;
    });
  };

  const evaluateFilter = (value: any, filter: FilterCondition): boolean => {
    switch (filter.operator) {
      case 'equals':
        return value === filter.value;
      case 'contains':
        return String(value).includes(filter.value);
      case 'startsWith':
        return String(value).startsWith(filter.value);
      case 'greaterThan':
        return value > filter.value;
      case 'lessThan':
        return value < filter.value;
      case 'between':
        return value >= filter.value[0] && value <= filter.value[1];
      case 'in':
        return filter.value.includes(value);
      default:
        return true;
    }
  };

  const filteredData = applyFilters(data, filters);

  return { filteredData, filters, setFilters };
}

// Filter UI Component
function FilterPanel({ columns, onApply }: Props) {
  const [selectedColumn, setSelectedColumn] = useState<string>('');
  const [operator, setOperator] = useState<string>('contains');
  const [value, setValue] = useState<any>('');

  const handleApply = () => {
    const filter: FilterCondition = {
      columnId: selectedColumn,
      operator: operator as any,
      value
    };
    onApply(filter);
  };

  return (
    <div className="filter-panel">
      <select value={selectedColumn} onChange={e => setSelectedColumn(e.target.value)}>
        <option>Select column...</option>
        {columns.map(col => <option key={col.id} value={col.id}>{col.name}</option>)}
      </select>
      <select value={operator} onChange={e => setOperator(e.target.value)}>
        <option value="contains">Contains</option>
        <option value="equals">Equals</option>
        <option value="startsWith">Starts With</option>
        <option value="greaterThan">Greater Than</option>
        <option value="lessThan">Less Than</option>
      </select>
      <input value={value} onChange={e => setValue(e.target.value)} placeholder="Filter value" />
      <button onClick={handleApply}>Apply</button>
    </div>
  );
}
```

### 3. Grouping (Rows & Columns)

```typescript
// src/hooks/useGrouping.ts
export interface GroupConfig {
  field: string;
  summary?: 'count' | 'sum' | 'avg' | 'min' | 'max';
}

export function useGrouping(data: GridRow[], groupByFields: string[]) {
  const groupData = (data: GridRow[], fields: string[]): GroupedData => {
    if (fields.length === 0) return { groups: [], ungrouped: data };

    const groups: Map<string, GridRow[]> = new Map();
    
    data.forEach(row => {
      const groupKey = fields.map(f => row[f]).join('|');
      if (!groups.has(groupKey)) {
        groups.set(groupKey, []);
      }
      groups.get(groupKey)!.push(row);
    });

    return {
      groups: Array.from(groups.entries()).map(([key, rows]) => ({
        key,
        values: fields.map((f, i) => ({ field: f, value: row[f] })),
        rows,
        count: rows.length,
        summary: calculateSummary(rows)
      }))
    };
  };

  return { groupedData: groupData(data, groupByFields) };
}

// Grouped Row Component
function GroupRow({ group, isExpanded, onToggle }: Props) {
  return (
    <>
      <tr className="group-header">
        <td colSpan={columns.length}>
          <button onClick={() => onToggle(group.key)}>
            {isExpanded ? '▼' : '▶'} {group.key} ({group.count} records)
          </button>
          {group.summary && <span className="summary">{group.summary}</span>}
        </td>
      </tr>
      {isExpanded && group.rows.map(row => (
        <tr key={row.id} className="group-data-row">{/* render cells */}</tr>
      ))}
    </>
  );
}
```

### 4. Frozen Rows & Columns

```typescript
// src/components/Grid/FrozenGrid.tsx
export interface FrozenGridProps {
  columns: GridColumn[];
  data: GridRow[];
  frozenColumnCount: number;
  frozenRowCount: number;
}

// Split columns into frozen and scrollable
const frozenColumns = columns.slice(0, frozenColumnCount);
const scrollableColumns = columns.slice(frozenColumnCount);

// Split rows into frozen and scrollable
const frozenRows = data.slice(0, frozenRowCount);
const scrollableRows = data.slice(frozenRowCount);

export function FrozenGrid({ columns, data, frozenColumnCount, frozenRowCount }: FrozenGridProps) {
  return (
    <div className="frozen-grid-container">
      {/* Top-left frozen area */}
      <div className="frozen-top-left">
        <table>
          <thead>
            {frozenColumns.map(col => <th key={col.id}>{col.name}</th>)}
          </thead>
          <tbody>
            {frozenRows.map(row => (
              <tr key={row.id}>
                {frozenColumns.map(col => (
                  <td key={`${row.id}-${col.id}`}>{row[col.id]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Top-right scrollable (frozen rows only) */}
      <div className="frozen-top-right scrollable-h">
        <table>
          <thead>
            {scrollableColumns.map(col => <th key={col.id}>{col.name}</th>)}
          </thead>
          <tbody>
            {frozenRows.map(row => (
              <tr key={row.id}>
                {scrollableColumns.map(col => (
                  <td key={`${row.id}-${col.id}`}>{row[col.id]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Bottom-left frozen columns */}
      <div className="frozen-bottom-left scrollable-v">
        <table>
          <tbody>
            {scrollableRows.map(row => (
              <tr key={row.id}>
                {frozenColumns.map(col => (
                  <td key={`${row.id}-${col.id}`}>{row[col.id]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Bottom-right scrollable both directions */}
      <div className="frozen-bottom-right scrollable-both">
        <table>
          <tbody>
            {scrollableRows.map(row => (
              <tr key={row.id}>
                {scrollableColumns.map(col => (
                  <td key={`${row.id}-${col.id}`}>{row[col.id]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// CSS for frozen grid
const frozenGridStyles = `
.frozen-grid-container {
  display: grid;
  grid-template-columns: auto 1fr;
  grid-template-rows: auto 1fr;
  height: 100%;
  overflow: hidden;
}

.frozen-top-left {
  grid-column: 1;
  grid-row: 1;
  overflow: hidden;
  border-right: 1px solid #ddd;
  border-bottom: 1px solid #ddd;
}

.frozen-top-right {
  grid-column: 2;
  grid-row: 1;
  overflow-x: auto;
  overflow-y: hidden;
  border-bottom: 1px solid #ddd;
}

.frozen-bottom-left {
  grid-column: 1;
  grid-row: 2;
  overflow-y: auto;
  overflow-x: hidden;
  border-right: 1px solid #ddd;
}

.frozen-bottom-right {
  grid-column: 2;
  grid-row: 2;
  overflow: auto;
}
`;
```

### 5. Pagination & Virtualization

```typescript
// src/hooks/usePagination.ts
export function usePagination(data: GridRow[], pageSize: number) {
  const [currentPage, setCurrentPage] = useState(0);
  
  const totalPages = Math.ceil(data.length / pageSize);
  const startIndex = currentPage * pageSize;
  const endIndex = startIndex + pageSize;
  const pageData = data.slice(startIndex, endIndex);

  return {
    pageData,
    currentPage,
    totalPages,
    goToPage: (page: number) => setCurrentPage(Math.max(0, Math.min(page, totalPages - 1)))
  };
}

// src/hooks/useVirtualization.ts (for large datasets)
export function useVirtualization(data: GridRow[], itemHeight: number, containerHeight: number) {
  const [scrollTop, setScrollTop] = useState(0);
  
  const startIndex = Math.floor(scrollTop / itemHeight);
  const visibleCount = Math.ceil(containerHeight / itemHeight);
  const endIndex = startIndex + visibleCount;
  
  const visibleData = data.slice(startIndex, endIndex);
  const offsetY = startIndex * itemHeight;

  return { visibleData, offsetY, startIndex, endIndex };
}
```

### 6. Configuration-Based Column Definitions

```typescript
// config/gridColumns.json
{
  "columns": [
    {
      "id": "emp_id",
      "name": "Employee ID",
      "dataType": "string",
      "width": 150,
      "visible": true,
      "filterable": true,
      "sortable": true,
      "frozen": true,
      "groupable": false
    },
    {
      "id": "emp_name",
      "name": "Name",
      "dataType": "string",
      "width": 200,
      "visible": true,
      "filterable": true,
      "sortable": true,
      "frozen": false,
      "groupable": true
    },
    {
      "id": "department",
      "name": "Department",
      "dataType": "select",
      "width": 150,
      "visible": true,
      "filterable": true,
      "sortable": true,
      "frozen": false,
      "groupable": true,
      "options": ["HR", "IT", "Sales", "Finance"]
    },
    {
      "id": "salary",
      "name": "Salary",
      "dataType": "number",
      "width": 120,
      "visible": true,
      "filterable": true,
      "sortable": true,
      "frozen": false,
      "groupable": false,
      "format": "currency",
      "formatOptions": { "currency": "USD" }
    }
  ]
}
```

## Data Flow

```
┌──────────────────────┐
│  API / Backend       │
│  GET /api/grid/data  │
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│  useGridData Hook    │
│  (React Query)       │
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│  Raw Data            │
└──────────┬───────────┘
           │ useGridFiltering
           ↓
┌──────────────────────┐
│  Filtered Data       │
└──────────┬───────────┘
           │ useGrouping
           ↓
┌──────────────────────┐
│  Grouped Data        │
└──────────┬───────────┘
           │ usePagination / useVirtualization
           ↓
┌──────────────────────┐
│  Paginated/Virtual   │
│  Data for Display    │
└──────────┬───────────┘
           │
           ↓
┌──────────────────────┐
│  <Grid /> Component  │
│  Renders to DOM      │
└──────────────────────┘
```

## Export Integration

```typescript
// src/hooks/useGridExport.ts
export function useGridExport() {
  const { gridData, selectedRows, columns } = useGridContext();

  const exportToFormat = async (format: 'excel' | 'csv' | 'pdf' | 'xml') => {
    // Send to Python export service
    const response = await fetch('/api/export/grid', {
      method: 'POST',
      body: JSON.stringify({
        format,
        data: selectedRows.length > 0 ? selectedRows : gridData,
        columns,
        config: gridConfig
      })
    });

    const blob = await response.blob();
    downloadFile(blob, `export.${getFileExtension(format)}`);
  };

  return { exportToFormat };
}

// UI Button
<button onClick={() => exportToFormat('excel')}>Export to Excel</button>
<button onClick={() => exportToFormat('csv')}>Export to CSV</button>
<button onClick={() => exportToFormat('pdf')}>Export to PDF</button>
<button onClick={() => exportToFormat('xml')}>Export to XML</button>
```

## Performance Considerations

1. **Virtualization** for large datasets (> 10k rows)
2. **React Query** for server state and caching
3. **Memoization** for expensive calculations
4. **Lazy loading** for grid initialization
5. **Debouncing** for filter/search input
6. **Column indexing** for fast lookups
