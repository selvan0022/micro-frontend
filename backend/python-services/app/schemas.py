"""Pydantic schemas for request/response validation"""

from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


# ==================== Authentication ====================

class LoginRequest(BaseModel):
    """Login request"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)


class TokenResponse(BaseModel):
    """Token response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    """Refresh token request"""
    refresh_token: str


class UserCreate(BaseModel):
    """Create user request"""
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=100)
    full_name: Optional[str] = None
    password: str = Field(..., min_length=6)
    role_ids: Optional[List[int]] = []


class UserResponse(BaseModel):
    """User response"""
    id: int
    username: str
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class RoleResponse(BaseModel):
    """Role response"""
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True


class PermissionResponse(BaseModel):
    """Permission response"""
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True


# ==================== Grid Data ====================

class GridDataCreate(BaseModel):
    """Create grid data request"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    value: float
    category: str = Field(..., min_length=1, max_length=50)
    status: str = Field(default="active", pattern="^(active|inactive|archived)$")
    data: Optional[dict] = None


class GridDataUpdate(BaseModel):
    """Update grid data request"""
    name: Optional[str] = None
    description: Optional[str] = None
    value: Optional[float] = None
    category: Optional[str] = None
    status: Optional[str] = None
    data: Optional[dict] = None


class GridDataResponse(BaseModel):
    """Grid data response"""
    id: int
    name: str
    description: Optional[str]
    value: float
    category: str
    status: str
    data: Optional[dict]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GridFilterParams(BaseModel):
    """Grid filter parameters"""
    search: Optional[str] = None
    category: Optional[str] = None
    status: Optional[str] = None
    sort_by: str = "created_at"
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=25, ge=1, le=100)


class GridListResponse(BaseModel):
    """Grid list response with pagination"""
    data: List[GridDataResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# ==================== Export ====================

class ExportRequest(BaseModel):
    """Export request"""
    format: str = Field(..., pattern="^(csv|excel|pdf|xml)$")
    filters: Optional[dict] = None
    include_headers: bool = True
    async_process: bool = False


class GridExportResponse(BaseModel):
    """Grid export response"""
    id: int
    user_id: int
    export_format: str
    file_name: str
    file_path: Optional[str]
    file_size: Optional[int]
    status: str
    row_count: Optional[int]
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ExportStatusResponse(BaseModel):
    """Export status response"""
    export_id: int
    status: str
    progress: int = 0
    error_message: Optional[str] = None


# ==================== Error ====================

class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    message: str
    details: Optional[dict] = None
    status_code: int


# ==================== Health ====================

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime
