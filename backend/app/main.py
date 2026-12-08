from fastapi import FastAPI

app = FastAPI(
    title="CareerOS API",
    description="Your Personal Career Command Center",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CareerOS!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "CareerOS"
    }