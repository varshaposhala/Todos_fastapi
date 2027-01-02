from fastapi import APIRouter,Depends,HTTPException,Path
from starlette import status
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from ..models import todos
from ..database import SessionLocal
from typing import Annotated
from .auth import get_current_user

router=APIRouter(
      prefix='/admin',
        tags=['admin']
)
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
user_dependency=Annotated[dict,Depends(get_current_user)]
db_dependency=Annotated[Session,Depends(get_db)]

@router.get("/todo",status_code=status.HTTP_200_OK)
def read_all(user:user_dependency,db:db_dependency):
    if user is None or user.get('user_role')!='admin':
        raise HTTPException(status_code=401,detail='Authentication Failed')
    return db.query(todos).all()
@router.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
def update_todo(user:user_dependency,db:Annotated[Session,Depends(get_db)],todo_id:int=Path(gt=0)):
    if user is None or user.get('user_role')!='admin':
        raise HTTPException(status_code=401,detail="authentication failed")
    todo_model=db.query(todos).filter(todos.id==todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code=400,detail="no content")
    db.query(todos).filter(todos.id==todo_id).delete()
    db.commit()

