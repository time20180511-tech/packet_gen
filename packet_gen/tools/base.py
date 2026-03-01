from abc import ABC, abstractmethod
from typing import Dict, Any, Type, Optional
from pydantic import BaseModel, Field

class BaseTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @property
    def args_schema(self) -> Type[BaseModel]:
        return BaseModel

    @abstractmethod
    def _run(self, **kwargs) -> Any:
        pass

    def run(self, context: Optional[Dict[str, Any]] = None, **kwargs) -> Any:
        if context:
            kwargs.update(context)
        return self._run(**kwargs)