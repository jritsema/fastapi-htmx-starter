import logging
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

app = FastAPI(title="FastAPI HTMX Starter")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    context = {"request": request, "message": "Hello World from the server"}
    return templates.TemplateResponse("index.html", context)


@app.get("/update", response_class=HTMLResponse)
async def update(request: Request):
    context = {"request": request, "message": "Updated message from the server"}
    return templates.TemplateResponse("message.html", context)


class NoHealthCheckFilter(logging.Filter):
    """disable health check logging"""

    def filter(self, record):
        return "GET /health" not in record.getMessage()


logging.getLogger("uvicorn.access").addFilter(NoHealthCheckFilter())


@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run(app, host="0.0.0.0", port=port)
