from fastapi import FastAPI,Depends,HTTPException,Path
from starlette import status
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
import models
from models import todos
from database import engine,SessionLocal
from typing import Annotated
app=FastAPI()
models.Base.metadata.create_all(bind=engine)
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
@app.get("/")
def read_all(db:Annotated[Session,Depends(get_db)]):
    return db.query(todos).all()
@app.get("/todos/{todo_id}",status_code=status.HTTP_200_OK)
def read_by_id(db:Annotated[Session,Depends(get_db)],todo_id:int=Path(gt=0)):
    todo_model=db.query(todos).filter(todos.id==todo_id).first()
    if todo_model is not None:
        return todo_model
    else:
        raise HTTPException(status_code=404,detail="todo not found")
@app.post("/todos",status_code=status.HTTP_201_CREATED)
def create_book(db:Annotated[Session,Depends(get_db)],todo_request:TodoRequest):
    todo_model=todos(**todo_request.model_dump())
    db.add(todo_model)
    db.commit()
@app.put("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
def update_todo(db:Annotated[Session,Depends(get_db)],todo_request:TodoRequest,todo_id:int=Path(gt=0)):
    todo_model=db.query(todos).filter(todos.id==todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code=400,detail="no content")
    todo_model.title=todo_request.title
    todo_model.description=todo_request.description
    todo_model.complete=todo_request.complete
    todo_model.priority=todo_request.priority
    db.add(todo_model)
    db.commit()
@app.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
def update_todo(db:Annotated[Session,Depends(get_db)],todo_request:TodoRequest,todo_id:int=Path(gt=0)):
    todo_model=db.query(todos).filter(todos.id==todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code=400,detail="no content")
    db.query(todos).filter(todos.id==todo_id).delete()
    db.commit()
    


