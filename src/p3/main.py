from fastapi import FastAPI

import p3.models.todos
from p3.database.db import engine
from p3.routers import admin, auth, todos, users

app = FastAPI()

p3.models.todos.Base.metadata.create_all(bind=engine)


@app.get("/healthy")
def health_check():
    return {"status": "healthy"}


app.include_router(admin.router)
app.include_router(todos.router)
app.include_router(auth.router)
app.include_router(users.router)


@app.get("/")
async def root():
    return {"message": "API working normally"}
