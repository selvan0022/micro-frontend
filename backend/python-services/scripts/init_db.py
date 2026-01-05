"""Database initialization script"""

import asyncio
import logging
from app.database import engine, Base, init_db, AsyncSessionLocal
from app.models import User, Role, Permission, UserRole, RolePermission, GridData, RefreshToken, GridExport, AuditLog
from app.auth import AuthUtil, SAMPLE_USERS
from app.config import settings
from sqlalchemy import select
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_database():
    """Initialize database with schema and sample data"""
    
    logger.info("Starting database initialization...")
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("✓ Database tables created")
    
    # Only proceed with sample data in development mode with database auth
    if settings.auth_mode == "database" and settings.environment == "development":
        await seed_database()
    else:
        logger.info("Skipping sample data (using JSON auth mode or production)")
    
    logger.info("✓ Database initialization completed")


async def seed_database():
    """Seed database with sample data"""
    
    async with AsyncSessionLocal() as session:
        try:
            # Create permissions
            permissions_data = [
                ("read:grid", "Read grid data"),
                ("create:grid", "Create grid data"),
                ("update:grid", "Update grid data"),
                ("delete:grid", "Delete grid data"),
                ("export:grid", "Export grid data"),
                ("manage:users", "Manage users"),
                ("manage:roles", "Manage roles"),
            ]
            
            permissions = {}
            for name, desc in permissions_data:
                perm = Permission(name=name, description=desc)
                session.add(perm)
                permissions[name] = perm
            
            await session.flush()
            logger.info(f"✓ Created {len(permissions)} permissions")
            
            # Create roles
            admin_role = Role(name="admin", description="Administrator with full access")
            user_role = Role(name="user", description="Regular user with limited access")
            viewer_role = Role(name="viewer", description="Read-only viewer")
            
            session.add_all([admin_role, user_role, viewer_role])
            await session.flush()
            
            # Assign permissions to roles
            admin_role.permissions = list(permissions.values())
            user_role.permissions = [
                permissions["read:grid"],
                permissions["create:grid"],
                permissions["export:grid"]
            ]
            viewer_role.permissions = [permissions["read:grid"]]
            
            logger.info("✓ Created 3 roles with permissions")
            
            # Create users
            admin_user = User(
                username="admin",
                email="admin@example.com",
                full_name="Admin User",
                hashed_password=AuthUtil.hash_password("admin123"),
                is_active=True,
                is_superuser=True
            )
            admin_user.roles = [admin_role]
            
            demo_user = User(
                username="user",
                email="user@example.com",
                full_name="Demo User",
                hashed_password=AuthUtil.hash_password("user123"),
                is_active=True,
                is_superuser=False
            )
            demo_user.roles = [user_role]
            
            viewer_user = User(
                username="viewer",
                email="viewer@example.com",
                full_name="Viewer User",
                hashed_password=AuthUtil.hash_password("viewer123"),
                is_active=True,
                is_superuser=False
            )
            viewer_user.roles = [viewer_role]
            
            session.add_all([admin_user, demo_user, viewer_user])
            await session.flush()
            logger.info("✓ Created 3 users (admin, user, viewer)")
            
            # Create sample grid data
            categories = ["Sales", "Marketing", "Operations", "Finance", "IT"]
            statuses = ["active", "inactive", "archived"]
            
            sample_data = [
                ("Q1 Revenue", "First quarter revenue", 250000.00, "Sales", "active"),
                ("Q2 Revenue", "Second quarter revenue", 275000.00, "Sales", "active"),
                ("Campaign A", "Marketing campaign A", 50000.00, "Marketing", "active"),
                ("Campaign B", "Marketing campaign B", 45000.00, "Marketing", "archived"),
                ("Operations Cost", "Monthly operations cost", 120000.00, "Operations", "active"),
                ("IT Budget", "IT department budget", 80000.00, "IT", "active"),
                ("Finance Review", "Quarterly financial review", 150000.00, "Finance", "active"),
                ("HR Expense", "HR department expense", 35000.00, "Operations", "active"),
                ("Marketing Spend", "Total marketing spend", 95000.00, "Marketing", "active"),
                ("Dev Cost", "Development cost", 125000.00, "IT", "active"),
                ("Sales Pipeline", "Active sales opportunities", 500000.00, "Sales", "active"),
                ("Cloud Services", "Cloud infrastructure cost", 25000.00, "IT", "inactive"),
                ("Training Budget", "Employee training budget", 15000.00, "Operations", "active"),
                ("Research", "Research and development", 75000.00, "IT", "active"),
                ("Consulting", "External consulting fees", 60000.00, "Finance", "active"),
            ]
            
            grid_items = []
            for name, desc, value, category, status in sample_data:
                item = GridData(
                    name=name,
                    description=desc,
                    value=value,
                    category=category,
                    status=status,
                    data={"source": "Demo Data", "type": category}
                )
                grid_items.append(item)
            
            session.add_all(grid_items)
            await session.flush()
            logger.info(f"✓ Created {len(grid_items)} sample grid data items")
            
            # Commit all changes
            await session.commit()
            logger.info("✓ All sample data committed successfully")
            
        except Exception as e:
            logger.error(f"Error seeding database: {e}")
            await session.rollback()
            raise


async def main():
    """Main entry point"""
    try:
        await init_database()
        logger.info("=" * 60)
        logger.info("DATABASE INITIALIZED SUCCESSFULLY")
        logger.info("=" * 60)
        logger.info(f"Auth Mode: {settings.auth_mode}")
        logger.info(f"Database: {settings.database_url}")
        logger.info("")
        logger.info("Default Credentials (if using database mode):")
        logger.info("  - admin / admin123 (admin role)")
        logger.info("  - user / user123 (user role)")
        logger.info("  - viewer / viewer123 (viewer role)")
        logger.info("")
        logger.info("Start the server with: python main.py")
        logger.info("=" * 60)
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
