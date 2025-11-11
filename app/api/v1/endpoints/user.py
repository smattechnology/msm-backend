import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Request, Response, HTTPException, status, Depends, UploadFile, File
from typing import List

from sqlalchemy.orm import Session

from app.core.config import settings
from app.api.v1.dependencies.auth_middleware import auth_middleware
from app.db import get_db
from app.models import User, AuthSession
from app.models.media import Media
from app.services.user import UserService
from app.sockets.connection_manager import sio
from app.schemas.user import UserCreate
from PIL import Image, UnidentifiedImageError

router = APIRouter()

import os
from pathlib import Path
from uuid import uuid4
import shutil
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session
from fastapi import UploadFile, HTTPException
import magic  # python-magic-bin for Windows or python-magic for Linux


def save_image(file: UploadFile, db: Session) -> Media:
    try:
        # Validate file size (e.g., 10MB max)
        MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
        file.file.seek(0, os.SEEK_END)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large. Maximum size is 10MB.")

        # Validate content type more rigorously
        ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/jpg"}
        ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}

        # Check both declared and actual MIME type
        if file.content_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(status_code=400, detail="Invalid file type. Only JPEG and PNG images allowed.")

        # Read first few bytes for magic number validation
        file_header = file.file.read(1024)
        file.file.seek(0)

        mime_type = magic.from_buffer(file_header, mime=True)
        if mime_type not in ALLOWED_MIME_TYPES:
            raise HTTPException(status_code=400, detail="Invalid image format detected.")

        # Determine safe extension
        original_ext = Path(file.filename).suffix.lower()
        if not original_ext or original_ext not in ALLOWED_EXTENSIONS:
            # Default to .jpg if extension is missing/invalid but MIME type is valid
            original_ext = ".jpg"

        # Prepare directories
        original_directory = Path(settings.UPLOAD_DIR) / "images"
        thumbnail_directory = Path(settings.UPLOAD_DIR) / "thumbnails"
        original_directory.mkdir(parents=True, exist_ok=True)
        thumbnail_directory.mkdir(parents=True, exist_ok=True)

        # Generate unique IDs (UUID4 is practically collision-free)
        unique_id = uuid4().hex

        # Paths - simplified without existence check
        original_path = original_directory / f"{unique_id}_original{original_ext}"
        thumb_path = thumbnail_directory / f"{unique_id}_thumbnail.jpg"  # Always JPEG for thumbnails

        # Save original file
        try:
            with original_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save image: {str(e)}")

        # Validate and process image
        try:
            with Image.open(original_path) as img:
                # Validate image dimensions
                MAX_DIMENSION = 5000
                if max(img.size) > MAX_DIMENSION:
                    original_path.unlink()  # Clean up
                    raise HTTPException(status_code=400, detail="Image dimensions too large.")

                # Convert to RGB if necessary (for JPEG compatibility)
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')

                # Generate thumbnail (always save as JPEG for consistency)
                img.thumbnail((100, 100), Image.Resampling.LANCZOS)
                img.save(thumb_path, "JPEG", quality=85, optimize=True)

                # Store image metadata
                width, height = img.size

        except UnidentifiedImageError:
            # Clean up invalid file
            if original_path.exists():
                original_path.unlink()
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid image.")

        # Create database record
        new_media = Media(
            filename=file.filename,
            filetype=mime_type,  # Use detected MIME type
            extension=original_ext,
            path=str(original_path),
            thumbnail=str(thumb_path)
        )

        db.add(new_media)
        db.commit()
        db.refresh(new_media)

        return new_media

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Cleanup on any unexpected error
        try:
            if 'original_path' in locals() and original_path.exists():
                original_path.unlink()
            if 'thumb_path' in locals() and thumb_path.exists():
                thumb_path.unlink()
        except:
            pass  # Cleanup failed, but don't mask original error

        raise HTTPException(status_code=500, detail=f"Image processing failed: {str(e)}")

    finally:
        # Always ensure file is closed
        try:
            file.file.close()
        except:
            pass

@router.post("/register")
async def route_register(data: UserCreate, request: Request, response: Response, db: Session = Depends(get_db)):
    user_service = UserService(db)
    user = user_service.register(data)
    return {
        "user": user.as_dict(),
        "message": "Registration successful. Please verify your email to activate your account."
    }


@router.post("/upload-avatar")
async def upload_avatar(file: UploadFile, session: AuthSession = Depends(auth_middleware),
                        db: Session = Depends(get_db)):
    print("Received type:", file.content_type)
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Invalid image type")

    media = save_image(file,db)
    session.user.info.profile = media.id
    db.commit()
    return {"original": media.path, "thumbnail": media.thumbnail}

# https://scontent.fspd6-1.fna.fbcdn.net/v/t39.30808-1/349165765_267707352480901_8572783836109781682_n.jpg?stp=dst-jpg_s200x200_tt6&_nc_cat=108&ccb=1-7&_nc_sid=1d2534&_nc_ohc=t-jLvKlS9Y0Q7kNvwF3e425&_nc_oc=AdnYNtpLnJaRCqqV0RF4M_nEeckuMR-dxGXDq8apfwE4a8XWxPMQajent1qEXFJ21Mw&_nc_zt=24&_nc_ht=scontent.fspd6-1.fna&_nc_gid=7lucoSZiSNLm8aT61IyFiw&oh=00_AfcvoRx2Z3ZLBQ_7OWDgza8wlK9Dy7HBsyYzndjlIUVkhw&oe=69021102
# https://scontent.fspd6-1.fna.fbcdn.net/v/t39.30808-6/480277336_1138445067936028_6765773132233474298_n.jpg?stp=dst-jpg_p180x540_tt6&_nc_cat=110&ccb=1-7&_nc_sid=833d8c&_nc_ohc=VsBVckPzlswQ7kNvwGck9kL&_nc_oc=AdmDmf25Xqie5TAGTxm4JSzFztdHDwO0LhUI2E3F27_HxjhDTvXXeZQF4M3qK5cSD_s&_nc_zt=23&_nc_ht=scontent.fspd6-1.fna&_nc_gid=itnPPh8n7fuE12XdlkDDPQ&oh=00_AfcOH1t9yV2zPxQ0i8CZ0oi-zTNC20MYXEVsp9fpDHYj2w&oe=690236B3


# https://scontent.fspd6-1.fna.fbcdn.net/v/t39.30808-6/476821412_1306056227273218_522752975682867655_n.jpg?_nc_cat=100&ccb=1-7&_nc_sid=a5f93a&_nc_ohc=nMWd0GmLbikQ7kNvwG8Qu7R&_nc_oc=Adkw3ugVk5EXci5BI-8zS4N2ncehm6lrSJQi8TtuCTwkbkFwwQtBxsv_K0WjvQtQhBk&_nc_zt=23&_nc_ht=scontent.fspd6-1.fna&_nc_gid=JWxMaFkFOU3WyTm9uql6qg&oh=00_AffwsPeY9fFqhyadDm3AjHel0gzSKC5Ht4e9JHfjJ5EaNA&oe=6902347C
# https://scontent.fspd6-1.fna.fbcdn.net/v/t39.30808-6/349165765_267707352480901_8572783836109781682_n.jpg?_nc_cat=108&ccb=1-7&_nc_sid=6ee11a&_nc_ohc=t-jLvKlS9Y0Q7kNvwECL0yB&_nc_oc=AdnnPq3ko_E4poUuvmYly5eL1QKyRiYfeKzkur9MFbE3EBc-tKJwBYbGNjvfP9mofK4&_nc_zt=23&_nc_ht=scontent.fspd6-1.fna&_nc_gid=c_JMn0QUK_4SP0FIWhGH0Q&oh=00_AffIiNEOuL_4-CG_-GtkUTVi2FRxFRnmGtWVIyfEwOg69g&oe=69023348
