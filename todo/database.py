from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

db_url="postgresql://postgres:varsha@localhost/TodoApplicationDatabase"
# db_url="sqlite:///./todosapp.db"
# engine=create_engine(db_url,connect_args={'check_same_thread':False})

engine=create_engine(db_url)
SessionLocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)
Base=declarative_base()
