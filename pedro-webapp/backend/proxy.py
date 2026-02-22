"""
Proxy сервер для API - перенаправляет запросы с frontend на backend
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
import httpx
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_URL = "http://localhost:8000"

@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy(request: Request, path: str):
    """Proxy все запросы на backend API"""
    
    url = f"{API_URL}/api/{path}"
    
    # Получаем query параметры
    query_params = dict(request.query_params)
    
    # Получаем тело запроса
    body = await request.body() if request.method in ["POST", "PUT"] else None
    
    # Получаем заголовки (без hop-by-hop заголовков)
    headers = {k: v for k, v in request.headers.items() 
               if k.lower() not in ["host", "content-length"]}
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.request(
                method=request.method,
                url=url,
                params=query_params,
                headers=headers,
                content=body,
                timeout=30.0
            )
            
            return Response(
                content=response.content,
                status_code=response.status_code,
                headers=dict(response.headers)
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "PEDRO Proxy API", "status": "running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5174)
