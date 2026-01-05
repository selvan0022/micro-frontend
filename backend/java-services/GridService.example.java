// Java Spring Boot Service Example
// GridService.java

package com.enterprise.grid.service;

import com.enterprise.grid.model.GridData;
import com.enterprise.grid.repository.GridDataRepository;
import com.enterprise.grid.dto.GridDataDTO;
import com.enterprise.grid.dto.GridExportRequest;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.cache.annotation.CacheEvict;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;

@Service
@Transactional(readOnly = true)
public class GridDataService {
    
    private static final Logger logger = LoggerFactory.getLogger(GridDataService.class);
    private final GridDataRepository repository;
    private final ExportServiceFactory exportServiceFactory;
    
    public GridDataService(
        GridDataRepository repository,
        ExportServiceFactory exportServiceFactory
    ) {
        this.repository = repository;
        this.exportServiceFactory = exportServiceFactory;
    }
    
    @Cacheable(value = "gridData", key = "#page + '-' + #size + '-' + #sortBy")
    public Page<GridDataDTO> getGridData(
        int page,
        int size,
        String sortBy,
        String sortDirection,
        List<FilterCriteria> filters
    ) {
        logger.info("Fetching grid data - page: {}, size: {}", page, size);
        
        Sort.Direction direction = Sort.Direction.fromString(sortDirection.toUpperCase());
        Pageable pageable = PageRequest.of(page, size, Sort.by(direction, sortBy));
        
        Page<GridData> data = repository.findAll(pageable);
        return data.map(this::convertToDTO);
    }
    
    public List<GridData> getGridDataForExport(List<FilterCriteria> filters) {
        logger.info("Fetching grid data for export");
        return repository.findAll();
    }
    
    @Transactional
    public GridData updateGridData(UUID id, GridDataDTO dto) {
        logger.info("Updating grid data - id: {}", id);
        
        GridData data = repository.findById(id)
            .orElseThrow(() -> new EntityNotFoundException("Grid data not found: " + id));
        
        data.setEmployeeName(dto.getEmployeeName());
        data.setDepartment(dto.getDepartment());
        data.setJobTitle(dto.getJobTitle());
        data.setSalary(dto.getSalary());
        
        return repository.save(data);
    }
    
    @Transactional
    public void deleteGridData(UUID id) {
        logger.info("Deleting grid data - id: {}", id);
        repository.deleteById(id);
    }
    
    public byte[] exportData(GridExportRequest request) throws Exception {
        logger.info("Exporting grid data - format: {}", request.getFormat());
        
        ExportService exportService = exportServiceFactory.getService(request.getFormat());
        return exportService.export(request);
    }
    
    private GridDataDTO convertToDTO(GridData data) {
        return new GridDataDTO(
            data.getId(),
            data.getEmployeeId(),
            data.getEmployeeName(),
            data.getEmail(),
            data.getDepartment(),
            data.getJobTitle(),
            data.getSalary(),
            data.getHireDate(),
            data.isActive()
        );
    }
}

// REST Controller
package com.enterprise.grid.controller;

import com.enterprise.grid.service.GridDataService;
import com.enterprise.grid.dto.GridDataDTO;
import org.springframework.data.domain.Page;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import java.util.UUID;

@RestController
@RequestMapping("/api/grid")
public class GridController {
    
    private final GridDataService gridService;
    
    public GridController(GridDataService gridService) {
        this.gridService = gridService;
    }
    
    @GetMapping("/{gridKey}/data")
    @PreAuthorize("hasPermission('grid', 'read')")
    public ResponseEntity<Page<GridDataDTO>> getGridData(
        @PathVariable String gridKey,
        @RequestParam(defaultValue = "0") int page,
        @RequestParam(defaultValue = "50") int size,
        @RequestParam(defaultValue = "id") String sortBy,
        @RequestParam(defaultValue = "asc") String sortDirection
    ) {
        Page<GridDataDTO> data = gridService.getGridData(page, size, sortBy, sortDirection, null);
        return ResponseEntity.ok(data);
    }
    
    @GetMapping("/{gridKey}/data/{id}")
    @PreAuthorize("hasPermission('grid', 'read')")
    public ResponseEntity<GridDataDTO> getGridDataById(
        @PathVariable String gridKey,
        @PathVariable UUID id
    ) {
        GridDataDTO data = gridService.getGridDataById(id);
        return ResponseEntity.ok(data);
    }
    
    @PostMapping("/{gridKey}/data")
    @PreAuthorize("hasPermission('grid', 'write')")
    public ResponseEntity<GridDataDTO> createGridData(
        @PathVariable String gridKey,
        @RequestBody GridDataDTO dto
    ) {
        GridData created = gridService.createGridData(dto);
        return ResponseEntity.status(201).body(convertToDTO(created));
    }
    
    @PutMapping("/{gridKey}/data/{id}")
    @PreAuthorize("hasPermission('grid', 'write')")
    public ResponseEntity<GridDataDTO> updateGridData(
        @PathVariable String gridKey,
        @PathVariable UUID id,
        @RequestBody GridDataDTO dto
    ) {
        GridData updated = gridService.updateGridData(id, dto);
        return ResponseEntity.ok(convertToDTO(updated));
    }
    
    @DeleteMapping("/{gridKey}/data/{id}")
    @PreAuthorize("hasPermission('grid', 'delete')")
    public ResponseEntity<Void> deleteGridData(
        @PathVariable String gridKey,
        @PathVariable UUID id
    ) {
        gridService.deleteGridData(id);
        return ResponseEntity.noContent().build();
    }
}
