from  fastapi import APIRouter,Depends
from starlette import status
from pydantic import BaseModel
from models import Users
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models import Users
from database import SessionLocal
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm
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
def authenticate_user(username:str,password:str,db):
    user=db.query(Users).filter(Users.username==username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password,user.hashed_password):
        return False
    return True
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
@router.post("/token")
def login_for_access_token(form_data:Annotated[OAuth2PasswordRequestForm,Depends()],db:db_depedency):
    user=authenticate_user(form_data.username,form_data.password,db)
    if not user:
        return 'Failed Authentication'
    return 'Successful Authentication'


    