"""Routes that serve the HTML UI pages."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, RedirectResponse

router = APIRouter()

STATIC_DIR = Path("static")


@router.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/test")


@router.get("/test", include_in_schema=False)
def test_page():
    return FileResponse(STATIC_DIR / "test.html")


@router.get("/inbox", include_in_schema=False)
def inbox_page():
    return FileResponse(STATIC_DIR / "inbox.html")
