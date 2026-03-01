from abc import ABC, abstractmethod
from typing import Dict, Any, List

class BasePipelineStep(ABC):
    @property
    @abstractmethod
    def step_name(self) -> str:
        pass

    @abstractmethod
    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        pass

class BasePipeline(ABC):
    @property
    @abstractmethod
    def pipeline_name(self) -> str:
        pass

    @property
    @abstractmethod
    def steps(self) -> List[BasePipelineStep]:
        pass

    def run(self, init_context: Dict[str, Any]) -> Dict[str, Any]:
        context = init_context.copy()
        for step in self.steps:
            try:
                context = step.run(context)
            except Exception as e:
                context["error"] = str(e)
                context["failed_step"] = step.step_name
                raise
        return context