from fastapi import FastAPI
app = FastAPI(title="Library App")

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}