from fastapi import APIRouter,Depends,HTTPException,Path
from starlette import status
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from ..models import todos
from ..database import SessionLocal
from typing import Annotated
from .auth import get_current_user

router=APIRouter()
class TodoRequest(BaseModel):
    title:str=Field(min_length=3)
    description:str=Field(min_length=3,max_length=100)
    priority:int=Field(gt=0,lt=6)
    complete:bool

    model_config={
        "json_schema_extra":{
            "example":{
                
  "complete": False,
  "priority": 1,
  "description": "learning fastapi",
  "title": "learn fastapi",
  "id": 1

            }

        }
    }
def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
user_dependency=Annotated[dict,Depends(get_current_user)]
@router.get("/",status_code=status.HTTP_200_OK)
def read_all(user:user_dependency,db:Annotated[Session,Depends(get_db)]):
    if user is None:
        raise HTTPException(status_code=401,detail="authentication failed")
    return db.query(todos).filter(todos.owner_id==user.get('id')).all()
@router.get("/todos/{todo_id}",status_code=status.HTTP_200_OK)
def read_by_id(user:user_dependency,db:Annotated[Session,Depends(get_db)],todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401,detail="authentication failed")
    todo_model=db.query(todos).filter(todos.id==todo_id).filter(todos.owner_id==user.get('id')).first()
    if todo_model is not None:
        return todo_model
    else:
        raise HTTPException(status_code=404,detail="todo not found")
@router.post("/todos",status_code=status.HTTP_201_CREATED)
def create_book(user:user_dependency,db:Annotated[Session,Depends(get_db)],todo_request:TodoRequest):
    if user is None:
        raise HTTPException(status_code=401,detail="authentication failed")
    todo_model=todos(**todo_request.model_dump(),owner_id=user.get('id'))
    db.add(todo_model)
    db.commit()
@router.put("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
def update_todo(user:user_dependency,db:Annotated[Session,Depends(get_db)],todo_request:TodoRequest,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401,detail="authentication failed")
    todo_model=db.query(todos).filter(todos.id==todo_id).filter(todos.owner_id==user.get('id')).first()
    if todo_model is None:
        raise HTTPException(status_code=400,detail="no content")
    todo_model.title=todo_request.title
    todo_model.description=todo_request.description
    todo_model.complete=todo_request.complete
    todo_model.priority=todo_request.priority
    db.add(todo_model)
    db.commit()
@router.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
def update_todo(user:user_dependency,db:Annotated[Session,Depends(get_db)],todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401,detail="authentication failed")
    todo_model=db.query(todos).filter(todos.id==todo_id).filter(todos.owner_id==user.get('id')).first()
    if todo_model is None:
        raise HTTPException(status_code=400,detail="no content")
    db.query(todos).filter(todos.id==todo_id).filter(todos.owner_id==user.get('id')).delete()
    db.commit()
    


