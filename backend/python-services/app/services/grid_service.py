"""Grid data service"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, and_, or_, desc, asc
from app.models import GridData, GridExport, AuditLog
from app.schemas import GridFilterParams, GridDataCreate, GridDataUpdate
import logging

logger = logging.getLogger(__name__)


class GridService:
    """Grid data service"""

    @staticmethod
    async def list_grid_data(
        db: AsyncSession,
        filters: GridFilterParams,
        user_id: int = None
    ):
        """List grid data with filtering and pagination"""
        
        query = select(GridData)
        
        # Apply filters
        filter_conditions = []
        
        if filters.search:
            search_term = f"%{filters.search}%"
            filter_conditions.append(
                or_(
                    GridData.name.ilike(search_term),
                    GridData.description.ilike(search_term)
                )
            )
        
        if filters.category:
            filter_conditions.append(GridData.category == filters.category)
        
        if filters.status:
            filter_conditions.append(GridData.status == filters.status)
        
        if filter_conditions:
            query = query.where(and_(*filter_conditions))
        
        # Apply sorting
        sort_column = getattr(GridData, filters.sort_by, GridData.created_at)
        if filters.sort_order == "desc":
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
        
        # Get total count
        count_query = select(func.count(GridData.id)).select_from(GridData)
        if filter_conditions:
            count_query = count_query.where(and_(*filter_conditions))
        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0
        
        # Apply pagination
        offset = (filters.page - 1) * filters.page_size
        query = query.offset(offset).limit(filters.page_size)
        
        result = await db.execute(query)
        data = result.scalars().all()
        
        return {
            "data": data,
            "total": total,
            "page": filters.page,
            "page_size": filters.page_size,
            "total_pages": (total + filters.page_size - 1) // filters.page_size
        }

    @staticmethod
    async def get_grid_data(
        db: AsyncSession,
        data_id: int
    ):
        """Get single grid data item"""
        
        query = select(GridData).where(GridData.id == data_id)
        result = await db.execute(query)
        return result.scalars().first()

    @staticmethod
    async def create_grid_data(
        db: AsyncSession,
        data: GridDataCreate,
        user_id: int
    ):
        """Create grid data"""
        
        grid_data = GridData(
            name=data.name,
            description=data.description,
            value=data.value,
            category=data.category,
            status=data.status,
            data=data.data
        )
        
        db.add(grid_data)
        await db.commit()
        await db.refresh(grid_data)
        
        # Log audit
        from app.services.auth_service import AuthService
        await AuthService.log_audit(
            db, user_id, "grid_create", "grid_data", grid_data.id,
            {"name": data.name}
        )
        
        return grid_data

    @staticmethod
    async def update_grid_data(
        db: AsyncSession,
        data_id: int,
        data: GridDataUpdate,
        user_id: int
    ):
        """Update grid data"""
        
        query = select(GridData).where(GridData.id == data_id)
        result = await db.execute(query)
        grid_data = result.scalars().first()
        
        if not grid_data:
            return None
        
        # Update fields
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(grid_data, field, value)
        
        await db.commit()
        await db.refresh(grid_data)
        
        # Log audit
        from app.services.auth_service import AuthService
        await AuthService.log_audit(
            db, user_id, "grid_update", "grid_data", grid_data.id,
            {"name": grid_data.name}
        )
        
        return grid_data

    @staticmethod
    async def delete_grid_data(
        db: AsyncSession,
        data_id: int,
        user_id: int
    ):
        """Delete grid data"""
        
        query = select(GridData).where(GridData.id == data_id)
        result = await db.execute(query)
        grid_data = result.scalars().first()
        
        if not grid_data:
            return False
        
        await db.delete(grid_data)
        await db.commit()
        
        # Log audit
        from app.services.auth_service import AuthService
        await AuthService.log_audit(
            db, user_id, "grid_delete", "grid_data", data_id,
            {"name": grid_data.name}
        )
        
        return True

    @staticmethod
    async def get_categories(db: AsyncSession):
        """Get all unique categories"""
        
        query = select(GridData.category).distinct()
        result = await db.execute(query)
        categories = result.scalars().all()
        return sorted(list(set(categories)))

    @staticmethod
    async def get_statistics(db: AsyncSession):
        """Get grid statistics"""
        
        # Total records
        total_query = select(func.count(GridData.id))
        total_result = await db.execute(total_query)
        total = total_result.scalar() or 0
        
        # Average value
        avg_query = select(func.avg(GridData.value))
        avg_result = await db.execute(avg_query)
        avg_value = float(avg_result.scalar() or 0)
        
        # Max value
        max_query = select(func.max(GridData.value))
        max_result = await db.execute(max_query)
        max_value = float(max_result.scalar() or 0)
        
        # Min value
        min_query = select(func.min(GridData.value))
        min_result = await db.execute(min_query)
        min_value = float(min_result.scalar() or 0)
        
        # By status
        status_query = select(GridData.status, func.count(GridData.id)).group_by(GridData.status)
        status_result = await db.execute(status_query)
        status_counts = dict(status_result.all())
        
        return {
            "total_records": total,
            "avg_value": round(avg_value, 2),
            "max_value": round(max_value, 2),
            "min_value": round(min_value, 2),
            "by_status": status_counts
        }
