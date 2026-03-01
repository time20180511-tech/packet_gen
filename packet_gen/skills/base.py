from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class SkillMetadata(BaseModel):
    skill_name: str = Field(description="技能唯一名称")
    description: str = Field(description="技能描述")
    trigger_keywords: List[str] = Field(default_factory=list, description="触发关键词")
    version: str = Field(default="1.0.0", description="技能版本")
    is_combo: bool = Field(default=False, description="是否为组合协议栈")

class BaseSkill(ABC):
    @property
    @abstractmethod
    def metadata(self) -> SkillMetadata:
        pass

    @property
    @abstractmethod
    def protocol_definition(self) -> Optional[Dict[str, Any]]:
        pass

    @property
    @abstractmethod
    def combo_stack(self) -> Optional[List[str]]:
        pass

    @abstractmethod
    def match(self, user_input: str) -> bool:
        pass

    @abstractmethod
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        pass