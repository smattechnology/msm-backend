import io
import os

from fastapi import APIRouter, Request, Response, HTTPException, status, Depends
from fastapi.responses import FileResponse

from sqlalchemy.orm import Session
from starlette.responses import StreamingResponse

from app.db import get_db
from app.models import Media

router = APIRouter()


@router.get("/image/{media_id}")
async def index(media_id: str, request: Request, original: bool = True, db: Session = Depends(get_db)):
    try:
        media: Media | None = db.query(Media).filter(Media.id == media_id).first()

        if not media:
            raise HTTPException(status_code=404, detail="Media not found")

        file_path = media.path if original else media.extension

        # Check if file exists
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Media file not found")

        media_type = media.filetype or "application/octet-stream"

        if not media_type.startswith("image"):
            raise HTTPException(status_code=404, detail="Media file type not supported")

        img_byte = open(file_path, "rb").read()

        return StreamingResponse(content=io.BytesIO(img_byte), media_type=media_type)

    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid media ID format")
