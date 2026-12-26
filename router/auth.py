from  fastapi import APIRouter,Depends
from starlette import status
from pydantic import BaseModel
from models import Users
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models import Users
from database import SessionLocal
from typing import Annotated
router=APIRouter()
bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
class user_request(BaseModel):
    email:str
    username:str
    firstname:str
    lastname:str
    role:str
    hashed_password:str
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
db_depedency=Annotated[Session,Depends(get_db)]
@router.post("/auth/createuser",status_code=status.HTTP_201_CREATED)
def create_user(db:db_depedency,userrequest:user_request):
    userrequest=Users(
        email=userrequest.email,
        username=userrequest.username,
        firstname=userrequest.firstname,
        lastname=userrequest.lastname,
        role=userrequest.role,
        hashed_password=bcrypt_context.hash(userrequest.hashed_password),
        is_active=True
        
    )
    db.add(userrequest)
    db.commit()

    