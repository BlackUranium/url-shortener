from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
	return {"message": "Halo, ini URL shorterner pertamaku:"}

@app.get("/ping")
def read_roof():
	return {"ping": "pong"}