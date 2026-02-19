from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import logging

from app.routes.get_products import router as products_router
from app.routes.search import router as search_router
from app.routes.dashboard import router as dashboard_router  
from app.routes.google_auth import router as google_auth_router
from app.routes.email_pass import router as email_pass
from app.routes.phoneAuth import router as phone_auth_router
from app.routes.handlelikes import router as handlelikes
from app.routes.handleUnlike import router as handleUnlike
from app.routes.cart import router as cart_router
from app.routes.searchProductbyId import router as searchProductbyId
from app.routes.handleAddress import router as handleAddress
from app.routes.productFilter import router as productFilter
from app.routes.users import router as users_router
from app.routes import brands, designers
from app.routes.handleFollowUnfollow import router as handleFollowUnfollow
from app.routes.recommendations import router as recommendations_router

# Initialize Logging 
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI App
app = FastAPI(
    title="Vogsnap API",
    description="API for managing products in Vogsnap",
    version="1.0.0"
)

# Custom handler to log request body on validation errors
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    body = await request.body()
    logger.error(f"422 Validation Error:\nURL: {request.url}\nBody: {body.decode()}\nDetails: {exc.errors()}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )

# Add session middleware for authentication
app.add_middleware(SessionMiddleware, secret_key="your-secret-key")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root Route
@app.get("/")
def root():
    logger.info("Root endpoint accessed")
    return {"message": "root vogsnap!"}

# Health Check Endpoint
@app.get("/health", tags=["Health Check"])
def health_check():
    return {"status": "ok"}

# Include Routers
app.include_router(products_router, prefix="/api")
app.include_router(phone_auth_router)
app.include_router(search_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(google_auth_router, prefix="/api/auth")
app.include_router(email_pass, prefix="/api/auth")
app.include_router(handlelikes)
app.include_router(handleUnlike)
app.include_router(cart_router)
app.include_router(searchProductbyId)
app.include_router(handleAddress)
app.include_router(productFilter)
app.include_router(users_router)
app.include_router(brands.router)
app.include_router(designers.router)
app.include_router(handleFollowUnfollow)
app.include_router(recommendations_router, prefix="/api")