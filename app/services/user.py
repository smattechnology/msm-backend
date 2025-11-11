import random
from pydantic import EmailStr
from sqlalchemy.orm import Session
from fastapi import Request, Response,HTTPException,status
from app.models.user import User, Email, Password, UserInfo
from app.schemas.user import UserCreate
from app.security.password_hasher import PasswordHasher
from app.types import Status


class UserService:
    def __init__(self, db:Session):
        self.db = db

    def get_by_email(self, email:EmailStr)->User | None:
        return self.__existing_email(email)

    def register(self,user_obj:UserCreate) ->User:
        existing_user = self.__existing_email(user_obj.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"email": "Email already registered"}
            )
        username = self.__generate_username(user_obj.email)
        password_hasher = PasswordHasher()

        # Hash password
        password_hash, password_salt = password_hasher.hash_password(user_obj.password)

        new_user = User(
            username=username
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)

        new_email = Email(
            user_id=new_user.id,
            address=str(user_obj.email),
            status=Status.ACTIVE.value
        )
        new_password = Password(
            user_id=new_user.id,
            password_hash=password_hash,
            salt=password_salt,
            status=Status.ACTIVE.value
        )
        new_info = UserInfo(
            user_id=new_user.id,
            first_name=user_obj.first_name,
            last_name=user_obj.last_name
        )
        # Add all at once
        self.db.add_all([new_user, new_email, new_password, new_info])
        self.db.commit()
        self.db.refresh(new_user)
        return new_user

    def __existing_email(self,email:EmailStr)->User | None:
        email = self.db.query(Email).filter(Email.address == email,Email.status == Status.ACTIVE).first()
        if not email:
            return None
        return email.user

    def __generate_username(self,email:str|EmailStr) -> str:
        # Generate unique username
        username_base = str(email).split("@")[0]
        username = username_base
        while self.db.query(User).filter(User.username == username).first() is not None:
            username = f"{username_base}{random.randint(0, 999):03}"
        return username