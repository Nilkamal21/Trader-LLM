from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

from backend.simulation.manager import SimulationManager
from backend.api.websocket import manager as ws_manager

router = APIRouter(prefix="/api")
sim_manager = SimulationManager()

class SpeedConfig(BaseModel):
    delay: float

@router.post("/start")
async def start_sim():
    if sim_manager.is_running:
        return {"status": "already_running"}
    # Pass our connection manager's broadcast method as the callback
    sim_manager.start(ws_manager.broadcast)
    return {"status": "started"}

@router.post("/pause")
async def pause_sim():
    if not sim_manager.is_running:
        return {"status": "already_paused"}
    sim_manager.stop()
    return {"status": "paused"}

@router.post("/reset")
async def reset_sim():
    sim_manager.reset()
    return {"status": "reset", "current_price": 100.0}

@router.get("/status")
async def get_status():
    return {
        "is_running": sim_manager.is_running,
        "round": sim_manager.state.current_round if sim_manager.state else 0,
        "current_price": sim_manager.state.price_history.current_price if sim_manager.state else 100.0,
        "delay": sim_manager.delay
    }

@router.post("/speed")
async def set_speed(config: SpeedConfig):
    if config.delay < 0.1 or config.delay > 10.0:
        raise HTTPException(status_code=400, detail="Delay must be between 0.1 and 10.0 seconds")
    sim_manager.delay = config.delay
    return {"status": "speed_updated", "delay": sim_manager.delay}

@router.get("/history")
async def get_history():
    """
    Returns historical price series and round logs for initial visualization loading.
    """
    if not sim_manager.state:
        return {"prices": [], "logs": []}
    
    return {
        "prices": sim_manager.state.price_history.get_price_series(),
        "logs": sim_manager.state.logs
    }

@router.get("/analytics")
async def get_analytics():
    """
    Returns calculated herding, volatility, and drawdown metrics for the simulation run.
    """
    from backend.analysis.analytics import calculate_analytics
    if not sim_manager.state:
        return calculate_analytics([], [])
    
    prices = sim_manager.state.price_history.get_price_series()
    logs = sim_manager.state.logs
    return calculate_analytics(logs, prices)

@router.get("/replay/list")
async def list_replays():
    return {"replays": sim_manager.list_saved_runs()}

@router.post("/replay/load")
async def load_replay_run(name: str):
    success = sim_manager.load_replay(name)
    if not success:
        raise HTTPException(status_code=404, detail="Saved run not found")
    return {
        "status": "loaded",
        "name": name,
        "prices": sim_manager.state.price_history.get_price_series() if sim_manager.state else [],
        "round": sim_manager.state.current_round if sim_manager.state else 0
    }

@router.post("/replay/save")
async def save_run(name: str):
    success = sim_manager.save_current_run(name)
    if not success:
        raise HTTPException(status_code=400, detail="Cannot save. Simulation state is empty or has no rounds.")
    return {"status": "saved", "name": name}
