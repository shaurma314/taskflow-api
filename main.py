import fastapi

app = fastapi.FastAPI()

@app.get("/health")
def get_health():
    return {"status": "ok"}