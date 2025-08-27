from fastapi import APIRouter
from pydantic import BaseModel
#from app.agents.strategy_agent import generate_strategy_async  # adjust import if needed

router = APIRouter()

class StrategyRequest(BaseModel):
    brand_name: str
    goal: str
    target_audience: str

@router.post("/strategy")
async def create_strategy(request: StrategyRequest):
    strategy = await generate_strategy_async(
        brand=request.brand_name,
        goal=request.goal,
        audience=request.target_audience,

    )
    return {"strategy": strategy}
