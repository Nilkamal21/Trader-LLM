import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from backend.api.routes import router as api_router, sim_manager
from backend.api.websocket import manager as ws_manager

app = FastAPI(title="Stock LLM Simulation Dashboard")

# Configure CORS so React frontend can fetch from port 5173
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount REST endpoints
app.include_router(api_router)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for live-streaming round updates.
    """
    await ws_manager.connect(websocket)
    
    # Send initial state snapshot upon connection
    initial_snapshot = {
        "type": "connection_established",
        "current_price": sim_manager.state.price_history.current_price if sim_manager.state else 100.0,
        "round": sim_manager.state.current_round if sim_manager.state else 0,
        "prices": sim_manager.state.price_history.get_price_series() if sim_manager.state else [100.0],
        "is_running": sim_manager.is_running
    }
    await websocket.send_json(initial_snapshot)
    
    try:
        while True:
            # We listen for keepalives or incoming messages from the client
            await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        print(f"[WS Endpoint] Client error: {e}")
        ws_manager.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
