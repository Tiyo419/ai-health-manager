"""Exercise Agent State Definition."""

from typing import Any, Dict, List, Optional


class ExerciseState(dict):
    """State for Exercise Planning Agent."""

    def __init__(
        self,
        user_message: str = "",
        user_id: str = "anonymous",
        session_id: str = "",
    ):
        super().__init__()
        self.user_message = user_message
        self.user_id = user_id
        self.session_id = session_id

        # User profile
        self.user_profile: Dict[str, Any] = {}
        self.fitness_level: str = "beginner"  # beginner, intermediate, advanced
        self.health_conditions: List[str] = []
        self.fitness_goals: List[str] = []

        # Exercise context
        self.exercise_type: str = ""  # cardio, strength, flexibility, mixed
        self.available_equipment: List[str] = []
        self.time_available: int = 30  # minutes
        self.location: str = "home"  # home, gym, outdoor

        # Generated plan
        self.workout_plan: Dict[str, Any] = {}
        self.exercises: List[Dict[str, Any]] = []
        self.safety_notes: List[str] = []

        # Analysis
        self.assessment: Dict[str, Any] = {}

        # Response
        self.response: str = ""
        self.error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_message": self.user_message,
            "user_id": self.user_id,
            "session_id": self.session_id,
            "fitness_level": self.fitness_level,
            "fitness_goals": self.fitness_goals,
            "exercise_type": self.exercise_type,
            "time_available": self.time_available,
            "workout_plan": self.workout_plan,
            "exercises": self.exercises,
            "safety_notes": self.safety_notes,
            "response": self.response,
        }
