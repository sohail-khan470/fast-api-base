from fastapi import APIRouter
from app.modules.users.router import router as users_router
from app.modules.roles.router import router as roles_router
from app.modules.auth.router import router as auth_router
from app.modules.admin.router import router as admin_router
from app.modules.job_postings.router import router as job_postings_router
from app.modules.categories.router import router as categories_router
from app.modules.locations.router import router as locations_router

router = APIRouter()

router.include_router(users_router)
router.include_router(roles_router)
router.include_router(auth_router)
router.include_router(admin_router)
router.include_router(job_postings_router)
router.include_router(categories_router)
router.include_router(locations_router)
