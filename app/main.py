from fastapi import FastAPI
from app.routes import strategy
from app.routes import users
from app.routes import auth as auth_routes
from fastapi.staticfiles import StaticFiles
import os
from app.routes import brands
from app.db.database import create_db_and_tables
from app.core.config import settings
from contextlib import asynccontextmanager
from app.dependencies import ensure_logo_directory_exists
from fastapi.middleware.cors import CORSMiddleware
# from fastapi.middleware.cors import CORSMiddleware

# Define the lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager for startup and shutdown events.
    Code before 'yield' runs on startup, code after 'yield' runs on shutdown.
    """
    # --- Startup Events ---
    print("Application starting up...")

    # Ensure database tables exist
    await create_db_and_tables()
    print("Database tables ensured.")

    # Ensure brand logo storage directory exists
    ensure_logo_directory_exists()
    print("Brand logo directory ensured.")

    yield  # Application is now ready to receive requests

    # --- Shutdown Events ---
    print("Application shutting down...")
    # Add any cleanup code here, e.g., closing database connections (though SQLAlchemy handles this well)


app = FastAPI(title="Social Media AI Agent", lifespan=lifespan)

# Define the origins that are allowed to access your API
# It's crucial to be as specific as possible for security reasons.
origins = [
    "http://localhost:8080",   # your frontend
    "http://127.0.0.1:8080",   # optional, in case you use 127.0.0.1
]

app.add_middleware(
     CORSMiddleware,
    allow_origins=origins,       # or ["*"] for all
    allow_credentials=True,
    allow_methods=["*"],         # allow all HTTP methods
    allow_headers=["*"],         # allow all headers
)

# Calculate the root directory that contains 'brands/logos'
# This path derivation is crucial. It effectively goes two levels up from 'logos'.
# e.g., /var/www/my_app/static/brands/logos -> /var/www/my_app/static/
STATIC_FILES_ROOT_DIR = os.path.abspath(os.path.join(settings.BRAND_LOGO_STORAGE_DIR, "../../"))

# Ensure the base static directory exists before mounting
# This is a good safety check, though `ensure_logo_directory_exists` will create the full path.
os.makedirs(STATIC_FILES_ROOT_DIR, exist_ok=True)

# Mount the static files directory at the specified URL prefix
app.mount(settings.STATIC_URL_PREFIX, StaticFiles(directory=STATIC_FILES_ROOT_DIR), name="static")
print(f"Mounted static files from {STATIC_FILES_ROOT_DIR} at {settings.STATIC_URL_PREFIX}")


app.include_router(strategy.router)
app.include_router(users.router)
app.include_router(auth_routes.router)
app.include_router(brands.router)

@app.get("/")
def root():
    return {"message": "Welcome to Social Media AI Agent API"}
