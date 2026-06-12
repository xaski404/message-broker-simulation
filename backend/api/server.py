import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import sys
import os
import json

# Add parent directory to path so we can import core module properly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.engine import SimulationEngine

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = SimulationEngine()
connected_clients = set()

async def simulation_loop():
    fps = 60
    dt = 1.0 / fps
    while True:
        engine.step(dt)
        state = engine.get_state_snapshot()
        
        dead_clients = set()
        for client in connected_clients:
            try:
                await client.send_json(state)
            except:
                dead_clients.add(client)
                
        for dead in dead_clients:
            connected_clients.remove(dead)
            
        await asyncio.sleep(dt)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(simulation_loop())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.add(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                cmd = json.loads(data)
                if cmd.get("type") == "UPDATE_PARAMS":
                    params = cmd.get("params", {})
                    if "message_rate" in params:
                        engine.message_rate = float(params["message_rate"])
                    if "processing_time" in params:
                        engine.processing_time = float(params["processing_time"])
                    if "max_queue_size" in params:
                        engine.max_queue_size = max(1, int(params["max_queue_size"]))
                    if "workers" in params:
                        engine.target_workers = max(1, min(8, int(params["workers"])))
            except json.JSONDecodeError:
                pass
                
    except WebSocketDisconnect:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.server:app", host="0.0.0.0", port=8000, reload=True)
