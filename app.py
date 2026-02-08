from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import SQLModel, Field, create_engine, Session, select
import settings
from typing import Annotated
from contextlib import asynccontextmanager

# Step-1: Create Database on Neon
# Step-2: Create .env file for environment variables
# Step-3: Create setting.py file for encrypting DatabaseURL
# Step-4: Create a Model
# Step-5: Create Engine
# Step-6: Create function for table creation
# Step-7: Create function for session management
# Step-8: Create contex manager for app lifespan
# Step-9: Create all endpoints of todo app


class Todo (SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    content: str = Field(index=True, min_length=3, max_length=54)
    status: bool = Field(default=False)


# engine is one for whole application
connection_string: str = str(settings.DATABASE_URL).replace(
    "postgresql", "postgresql+psycopg")
engine = create_engine(connection_string, pool_recycle=300, pool_size=10, echo=True)


def create_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    print('Creating Tables')
    create_tables()
    print("Tables Created")
    yield

async def lifespan(app:FastAPI):
    print('Creating Tables')
    create_tables()
    print('Tables Created')
    yield

app = FastAPI(lifespan=lifespan, title='TODOBeee', version='1.0.0')

@app.get('/')
async def root():
    return {'message':'Welcome to TODOBeee todo app!'}

@app.post('/todos/')
async def create_todos(todo : Todo, session:Annotated[Session, Depends(get_session)]):
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return todo

@app.get('/todos/', response_model=list[Todo])
async def get_all(session:Annotated[Session,Depends(get_session)]):
    todos = session.exec(select(Todo)).all()
    if todos:
        return todos
    else:
        raise HTTPException(status_code=404, details='No task found!') 


@app.get(f'/todos{id}/', response_model=Todo)
@app.get('/todos/{id}/', response_model=Todo)
async def get_single_todo(id : int, session:Annotated[Session,Depends(get_session)]):
    todos = session.exec(select(Todo).where(Todo.id==id)).first()
    if todos:
        return todos
    else:
        raise HTTPException(status_code=404, detail='No task found!') 

@app.put(f'/todos{id}/')
@app.put('/todos/{id}/')
async def edit_todo(id : int, todo : Todo, session:Annotated[Session,Depends(get_session)]):
    existing_todo = session.exec(select(Todo).where(Todo.id==id)).first()
    if existing_todo:
        existing_todo.content = todo.content
        existing_todo.status = todo.status
        session.add(existing_todo)
        session.commit()
        session.refresh(existing_todo)
        return existing_todo
    else:
        raise HTTPException(status_code=404, details='No task found!')


@app.delete(f'/todos{id}/')
@app.delete('/todos/{id}/')
async def delete_todo(id : int, session:Annotated[Session,Depends(get_session)]):
    #deleting_todo = session.exe(select(Todo).where(Todo.id==id)).first()
    deleting_todo = session.get(Todo,id)
    if deleting_todo:
        session.delete(deleting_todo)
        session.commit()
        return {'message' : 'Your Task successfully deleted!'}
    else:
        raise HTTPException(status_code=404, details='No task found!')
