"""Authentication service"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models import User, Role, RefreshToken, AuditLog
from app.auth import AuthUtil, SAMPLE_USERS
from app.config import settings
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """Authentication service"""

    @staticmethod
    async def authenticate_user(
        db: AsyncSession,
        username: str,
        password: str,
        ip_address: str = None
    ):
        """Authenticate user and return user data"""
        
        # Test account bypass (hardcoded for testing)
        if username == "test" and password == "test@123":
            return {
                "id": "test-user-id",
                "username": "test",
                "email": "test@example.com",
                "roles": ["admin", "user"],
                "permissions": ["read", "write", "delete", "export"],
                "is_active": True
            }
        
        if settings.auth_mode == "json":
            # JSON mode authentication
            user = SAMPLE_USERS.get(username)
            if not user or not AuthUtil.verify_password(password, user["hashed_password"]):
                logger.warning(f"Failed login attempt for user: {username}")
                return None
            
            # Log audit
            await AuthService.log_audit(
                db, None, "user_login", "user", user["id"],
                {"username": username}, ip_address
            )
            
            return user
        
        else:
            # Database mode authentication
            query = select(User).where(User.username == username)
            result = await db.execute(query)
            user = result.scalars().first()
            
            if not user or not AuthUtil.verify_password(password, user.hashed_password):
                logger.warning(f"Failed login attempt for user: {username}")
                return None
            
            # Load roles
            role_query = select(Role).select_from(User).where(User.id == user.id)
            roles_result = await db.execute(
                select(Role).join(User.roles).where(User.id == user.id)
            )
            roles = roles_result.scalars().all()
            
            # Log audit
            await AuthService.log_audit(
                db, user.id, "user_login", "user", user.id,
                {"username": username}, ip_address
            )
            
            return {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "is_active": user.is_active,
                "roles": [r.name for r in roles],
                "created_at": user.created_at
            }

    @staticmethod
    async def create_refresh_token(
        db: AsyncSession,
        user_id: int
    ) -> str:
        """Create and save refresh token"""
        
        token = AuthUtil.create_refresh_token({"sub": str(user_id)})
        expires_at = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
        
        refresh_token = RefreshToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )
        db.add(refresh_token)
        await db.commit()
        
        return token

    @staticmethod
    async def verify_refresh_token(
        db: AsyncSession,
        token: str
    ) -> dict:
        """Verify refresh token"""
        
        payload = AuthUtil.verify_token(token)
        if not payload:
            return None
        
        query = select(RefreshToken).where(RefreshToken.token == token)
        result = await db.execute(query)
        refresh_token = result.scalars().first()
        
        if not refresh_token or refresh_token.is_revoked or refresh_token.expires_at < datetime.utcnow():
            return None
        
        return {"user_id": refresh_token.user_id}

    @staticmethod
    async def revoke_refresh_token(
        db: AsyncSession,
        token: str
    ):
        """Revoke refresh token"""
        
        query = select(RefreshToken).where(RefreshToken.token == token)
        result = await db.execute(query)
        refresh_token = result.scalars().first()
        
        if refresh_token:
            refresh_token.is_revoked = True
            await db.commit()

    @staticmethod
    async def log_audit(
        db: AsyncSession,
        user_id: int,
        action: str,
        resource: str = None,
        resource_id: int = None,
        details: dict = None,
        ip_address: str = None
    ):
        """Log audit event"""
        
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            details=details,
            ip_address=ip_address
        )
        db.add(audit_log)
        try:
            await db.commit()
        except Exception as e:
            logger.error(f"Failed to log audit: {e}")
            await db.rollback()
