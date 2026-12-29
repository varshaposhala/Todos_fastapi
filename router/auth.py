from datetime import datetime, timedelta, timezone

from  fastapi import APIRouter,Depends, HTTPException
from starlette import status
from pydantic import BaseModel
from models import Users
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from models import Users
from database import SessionLocal
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import JWTError, jwt

router=APIRouter(
    prefix='/auth',
    tags=['auth']
)
SECRET_KEY='3edc0342fac46916f36d1ee8e772f3e8a09dccbffecc47b2ca6d4fbe5cf3a7bf'
ALGORITHM='HS256'
bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
oauth2_bearer=OAuth2PasswordBearer(tokenUrl='auth/token')
class user_request(BaseModel):
    email:str
    username:str
    firstname:str
    lastname:str
    role:str
    hashed_password:str
class Token(BaseModel):
    access_token:str
    token_type:str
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
    return user
def create_access_token(username:str,user_id:int,role:str,expires_delta=timedelta):

    encode={'sub':username,'id':user_id,'role':role}
    expires=datetime.now(timezone.utc)+expires_delta
    encode.update({'exp':expires})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)
def get_current_user(token:Annotated[str,Depends(oauth2_bearer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:int=payload.get('id')
        user_role:str=payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='Could not validate user')
        return {'username':username,'id':user_id,'user_role':user_role}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='Could not validate user')
@router.post("/createuser",status_code=status.HTTP_201_CREATED)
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
@router.post("/token",response_model=Token)
def login_for_access_token(form_data:Annotated[OAuth2PasswordRequestForm,Depends()],db:db_depedency):
    user=authenticate_user(form_data.username,form_data.password,db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail='Could not validate user')
    token=create_access_token(user.username,user.id,user.role,timedelta(minutes=20))
    return {'access_token':token,'token_type':"bearer"}


    