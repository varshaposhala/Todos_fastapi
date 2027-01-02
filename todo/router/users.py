from fastapi import APIRouter,Depends,HTTPException,Path
from starlette import status
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from ..models import Users
from ..database import SessionLocal
from typing import Annotated
from .auth import get_current_user
from passlib.context import CryptContext
bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
class user_request(BaseModel):
    old_password:str
    new_password:str
router=APIRouter(
      prefix='/user',
        tags=['user']
)
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
user_dependency=Annotated[dict,Depends(get_current_user)]
db_dependency=Annotated[Session,Depends(get_db)]

@router.get("/",status_code=status.HTTP_200_OK)
def get_user(user:user_dependency,db:db_dependency):
    if user is None :
        raise HTTPException(status_code=401,detail='Authentication Failed')
    user_model=db.query(Users).filter(Users.id==user.get('id')).first()
    if user_model is None:
        raise HTTPException(status_code=400,detail="no content")
    return user_model
    
@router.put("/changepassword",status_code=status.HTTP_204_NO_CONTENT)
def update_password(user:user_dependency,db:db_dependency,userrequest:user_request):
    if user is None :
        raise HTTPException(status_code=401,detail='Authentication Failed')
    user_model=db.query(Users).filter(Users.id==user.get('id')).first()
    if user_model is None:
        raise HTTPException(status_code=400,detail="no content")
    if not bcrypt_context.verify(userrequest.old_password,user_model.hashed_password):
        raise HTTPException(status_code=status.HTTP_203_NON_AUTHORITATIVE_INFORMATION,detail="not correct password")
    user_model.hashed_password=bcrypt_context.hash(userrequest.new_password)
    db.add(user_model)
    db.commit()

