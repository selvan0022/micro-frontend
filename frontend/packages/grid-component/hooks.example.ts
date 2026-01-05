// React Hook: useGridData
// Purpose: Handle grid data fetching with caching and filtering

import { useQuery, useMutation } from '@tanstack/react-query';
import { useState, useCallback } from 'react';

export function useGridData(gridKey: string) {
  const [filters, setFilters] = useState([]);
  const [sortBy, setSortBy] = useState({ field: 'id', direction: 'asc' });
  const [pagination, setPagination] = useState({ page: 0, pageSize: 50 });

  // Fetch grid data
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['gridData', gridKey, filters, sortBy, pagination],
    queryFn: async () => {
      const params = new URLSearchParams({
        page: pagination.page,
        pageSize: pagination.pageSize,
        sortBy: sortBy.field,
        sortDirection: sortBy.direction
      });

      // Add filters to query params
      filters.forEach((filter, index) => {
        params.append(`filter[${index}].columnId`, filter.columnId);
        params.append(`filter[${index}].operator`, filter.operator);
        params.append(`filter[${index}].value`, filter.value);
      });

      const response = await fetch(`/api/grid/${gridKey}/data?${params}`);
      if (!response.ok) throw new Error('Failed to fetch grid data');
      return response.json();
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000,    // 10 minutes
  });

  // Export data mutation
  const exportMutation = useMutation({
    mutationFn: async (format: 'excel' | 'csv' | 'pdf' | 'xml') => {
      const response = await fetch(`/api/export/${format}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          data: data?.rows || [],
          columns: data?.columns || [],
          filters,
          sortBy
        })
      });

      if (!response.ok) throw new Error('Export failed');
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `export-${new Date().toISOString()}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    }
  });

  const applyFilter = useCallback((filter) => {
    setFilters(prev => [...prev, filter]);
    setPagination({ page: 0, pageSize: 50 }); // Reset to first page
  }, []);

  const removeFilter = useCallback((index) => {
    setFilters(prev => prev.filter((_, i) => i !== index));
  }, []);

  const updateSort = useCallback((field, direction) => {
    setSortBy({ field, direction });
  }, []);

  const goToPage = useCallback((page) => {
    setPagination(prev => ({ ...prev, page }));
  }, []);

  return {
    rows: data?.rows || [],
    columns: data?.columns || [],
    totalRows: data?.total || 0,
    isLoading,
    error,
    refetch,
    filters,
    applyFilter,
    removeFilter,
    sortBy,
    updateSort,
    pagination,
    goToPage,
    exportData: exportMutation.mutate,
    isExporting: exportMutation.isPending
  };
}

// Usage Example:
/*
function GridPage() {
  const grid = useGridData('employee-grid');

  return (
    <div>
      <Grid
        columns={grid.columns}
        rows={grid.rows}
        onFilter={grid.applyFilter}
        onSort={grid.updateSort}
        onExport={grid.exportData}
      />
      <Pagination
        current={grid.pagination.page}
        total={grid.totalRows}
        pageSize={grid.pagination.pageSize}
        onPageChange={grid.goToPage}
      />
    </div>
  );
}
*/
