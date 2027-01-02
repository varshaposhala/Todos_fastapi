from fastapi import FastAPI
from .models import Base
from .database import engine
from .router import auth,todo,admin,users
app=FastAPI()
Base.metadata.create_all(bind=engine)
@app.get("/healthy")
def health_check():
    return {'status':'healthy'}
app.include_router(auth.router)
app.include_router(todo.router)
app.include_router(admin.router)
app.include_router(users.router)
