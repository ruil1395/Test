"""
Сервер для PEDRO Web App - обслуживает frontend и API через один порт
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response, HTMLResponse
from fastapi.staticfiles import StaticFiles
import httpx
import os
from pathlib import Path

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_URL = "http://localhost:8000"
FRONTEND_DIR = Path("/workspaces/Test/pedro-webapp/frontend")

# Обслуживаем статические файлы
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
async def root():
    """Отдаем frontend"""
    html_content = (FRONTEND_DIR / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html_content)


@app.get("/admin")
async def admin_panel():
    """Админ панель"""
    admin_html = (Path(__file__).parent / "admin.html").read_text(encoding="utf-8")
    return HTMLResponse(content=admin_html)

@app.get("/api/{path:path}")
async def api_proxy(request: Request, path: str):
    """Proxy для API запросов"""
    url = f"{API_URL}/api/{path}"
    query_params = dict(request.query_params)
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=url,
                params=query_params,
                timeout=30.0
            )
            
            return JSONResponse(
                content=response.json(),
                status_code=response.status_code
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/{path:path}")
async def api_proxy_post(request: Request, path: str):
    """Proxy для POST запросов к API"""
    url = f"{API_URL}/api/{path}"
    query_params = dict(request.query_params)
    body = await request.body()
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method="POST",
                url=url,
                params=query_params,
                content=body,
                timeout=30.0
            )
            
            return JSONResponse(
                content=response.json(),
                status_code=response.status_code
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5174)
