from abc import ABC, abstractmethod
from typing import Dict, Any, List
from pydantic import BaseModel

class ValidationResult(BaseModel):
    level: str
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []

class BaseValidationRule(ABC):
    @property
    @abstractmethod
    def rule_name(self) -> str:
        pass

    @property
    @abstractmethod
    def level(self) -> str:
        pass

    @abstractmethod
    def validate(self, context: Dict[str, Any]) -> ValidationResult:
        pass