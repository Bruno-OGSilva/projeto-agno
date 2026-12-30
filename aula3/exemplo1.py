from fastapi import FastAPI
import uvicorn

app = FastAPI(
title="FastAPI Asimov",
    description="Uma API simples para demonstrar o uso do FastAPI",
    version="1.0.0",
    contact={
        "name": "Asimov",
        "email": "asimov@fastapi.com"
    },

)

@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.get("/hello/{name}")
def read_hello_name(name: str):
    return {"message": f"Hello {name}"}

if __name__ == "__main__":
    uvicorn.run("exemplo1:app", host="0.0.0.0", port=8000, reload=True)