"""Agent API endpoints for specialized agents.

This module provides API endpoints for:
- NutritionAgent: Food analysis and dietary recommendations
- EnvironmentAgent: Air quality and weather health advice
- ExerciseAgent: Workout plans and fitness recommendations
"""

import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.agents.environment import EnvironmentAgent, EnvironmentState
from app.agents.exercise import ExerciseAgent, ExerciseState
from app.agents.nutrition import NutritionAgent, NutritionState
from app.api.deps import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/agents", tags=["agents"])


# ==================== Request/Response Models ====================

class NutritionAnalyzeRequest(BaseModel):
    """Request model for nutrition analysis."""
    description: str = Field(..., description="Food description or meal description")
    user_id: str | None = Field(None, description="User ID for personalized recommendations")


class NutritionAnalyzeResponse(BaseModel):
    """Response model for nutrition analysis."""
    success: bool
    foods: list[dict] = []
    total_nutrition: dict = {}
    health_score: float = 0.0
    recommendations: list[str] = []
    response: str = ""


class EnvironmentQueryRequest(BaseModel):
    """Request model for environment query."""
    location: str = Field(..., description="City name or location query (e.g., '北京市')")
    query_type: str = Field("all", description="Query type: 'air', 'weather', 'all'")


class EnvironmentQueryResponse(BaseModel):
    """Response model for environment query."""
    success: bool
    location: dict = {}
    air_quality: dict | None = None
    weather: dict | None = None
    health_risk: dict | None = None
    recommendations: list[dict] = []
    response: str = ""


class ExercisePlanRequest(BaseModel):
    """Request model for exercise plan."""
    goal: str = Field(..., description="Fitness goal (e.g., '减脂', '增肌', '健康')")
    fitness_level: str = Field("beginner", description="Fitness level: 'beginner', 'intermediate', 'advanced'")
    time_minutes: int = Field(30, description="Available time in minutes")
    user_id: str | None = Field(None, description="User ID for personalized plan")


class ExercisePlanResponse(BaseModel):
    """Response model for exercise plan."""
    success: bool
    workout_plan: dict = {}
    exercises: list[dict] = []
    safety_notes: list[str] = []
    fitness_level: str = ""
    fitness_goals: list[str] = []
    response: str = ""


# ==================== Nutrition Agent Endpoints ====================

@router.post("/nutrition/analyze", response_model=NutritionAnalyzeResponse)
async def analyze_nutrition(
    request: NutritionAnalyzeRequest,
    current_user: Any = Depends(get_current_user),
) -> NutritionAnalyzeResponse:
    """Analyze food nutrition and provide dietary recommendations.

    Args:
        request: Nutrition analysis request with food description
        current_user: Current authenticated user

    Returns:
        Nutrition analysis results including food breakdown,
        nutrition data, health score, and recommendations
    """
    try:
        logger.info(f"[nutrition/analyze] Analyzing: {request.description[:50]}...")

        # Create agent
        agent = NutritionAgent()

        # Create state
        state = NutritionState(
            user_message=request.description,
            user_id=request.user_id or getattr(current_user, 'id', 'anonymous'),
        )

        # Process
        result = await agent.process(state)

        return NutritionAnalyzeResponse(
            success=True,
            foods=result.get('extracted_foods', []),
            total_nutrition=result.get('total_nutrition', {}),
            health_score=result.get('health_score', 0.0),
            recommendations=result.get('recommendations', []),
            response=result.get('response', ''),
        )

    except Exception as e:
        logger.error(f"[nutrition/analyze] Error: {e}")
        return NutritionAnalyzeResponse(
            success=False,
            response=f"分析失败: {str(e)}",
        )


# ==================== Environment Agent Endpoints ====================

@router.post("/environment/query", response_model=EnvironmentQueryResponse)
async def query_environment(
    request: EnvironmentQueryRequest,
    current_user: Any = Depends(get_current_user),
) -> EnvironmentQueryResponse:
    """Query environment data (air quality, weather) for a location.

    Args:
        request: Environment query request with location
        current_user: Current authenticated user

    Returns:
        Environment data including air quality, weather,
        health risk assessment, and recommendations
    """
    try:
        logger.info(f"[environment/query] Querying: {request.location}")

        # Create agent
        agent = EnvironmentAgent()

        # Create state
        state = EnvironmentState(
            user_message=f"查询{request.location}的环境信息",
            user_id=getattr(current_user, 'id', 'anonymous'),
            location_query=request.location,
        )

        # Process
        result = await agent.process(state)

        # Filter results based on query_type
        air_quality = result.get('air_quality')
        weather = result.get('weather')

        if request.query_type == 'air':
            weather = None
        elif request.query_type == 'weather':
            air_quality = None

        return EnvironmentQueryResponse(
            success=True,
            location=result.get('location', {}),
            air_quality=air_quality,
            weather=weather,
            health_risk=result.get('health_risk'),
            recommendations=result.get('recommendations', []),
            response=result.get('response', ''),
        )

    except Exception as e:
        logger.error(f"[environment/query] Error: {e}")
        return EnvironmentQueryResponse(
            success=False,
            response=f"查询失败: {str(e)}",
        )


# ==================== Exercise Agent Endpoints ====================

@router.post("/exercise/plan", response_model=ExercisePlanResponse)
async def create_exercise_plan(
    request: ExercisePlanRequest,
    current_user: Any = Depends(get_current_user),
) -> ExercisePlanResponse:
    """Create a personalized exercise plan.

    Args:
        request: Exercise plan request with fitness goal and preferences
        current_user: Current authenticated user

    Returns:
        Personalized workout plan including exercises,
        safety notes, and recommendations
    """
    try:
        logger.info(f"[exercise/plan] Creating plan: {request.goal}, {request.fitness_level}")

        # Create agent
        agent = ExerciseAgent()

        # Create state
        state = ExerciseState(
            user_message=f"我想要{request.goal}，适合{request.fitness_level}，{request.time_minutes}分钟",
            user_id=request.user_id or getattr(current_user, 'id', 'anonymous'),
        )

        # Set additional state properties
        state.fitness_level = request.fitness_level
        state.fitness_goals = [request.goal]
        state.time_available = request.time_minutes

        # Process
        result = await agent.process(state)

        return ExercisePlanResponse(
            success=True,
            workout_plan=result.get('workout_plan', {}),
            exercises=result.get('exercises', []),
            safety_notes=result.get('safety_notes', []),
            fitness_level=result.get('fitness_level', ''),
            fitness_goals=result.get('fitness_goals', []),
            response=result.get('response', ''),
        )

    except Exception as e:
        logger.error(f"[exercise/plan] Error: {e}")
        return ExercisePlanResponse(
            success=False,
            response=f"创建计划失败: {str(e)}",
        )
