from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import SQLModel, Field, create_engine, Session, select
import settings
from typing import Annotated
from contextlib import asynccontextmanager

class Todo(SQLModel, table=True):
    id : int | None = Field(default=None, primary_key=True)
    content : str = Field(index=True, min_length=3, max_length=100)
    status : bool = Field(default=False)

Connection_string : str = str(settings.DATABASE_URL).replace('postgresql','postgresql+psycopg')
engine = create_engine(Connection_string, connect_args={'sslmode':'require'}, pool_recycle=300, pool_size=10, echo=True)

def create_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session

@asynccontextmanager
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
async def get_single_todo(id : int, session:Annotated[Session,Depends(get_session)]):
    todos = session.exec(select(Todo).where(Todo.id==id)).first()
    if todos:
        return todos
    else:
        raise HTTPException(status_code=404, detail='No task found!') 

@app.put(f'/todos{id}/')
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
async def delete_todo(id : int, session:Annotated[Session,Depends(get_session)]):
    #deleting_todo = session.exe(select(Todo).where(Todo.id==id)).first()
    deleting_todo = session.get(Todo,id)
    if delete_todo:
        session.delete(deleting_todo)
        session.commit()
        return {'message' : 'Your Task successfully deleted!'}
    else:
        raise HTTPException(status_code=404, details='No task found!')