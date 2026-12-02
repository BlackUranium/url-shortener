from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Halo, ini URL shortener pertamaku"}


@app.get("/ping")
def read_ping():
    return {"ping": "pong"}
