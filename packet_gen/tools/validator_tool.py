from typing import Dict, Any, Type
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)

from .base import BaseTool

class ValidatorArgs(BaseModel):
    packet: Any = Field(description="待验证报文")
    protocol_defs: Dict[str, Any] = Field(default_factory=dict)
    packet_fields: Dict[str, Any] = Field(default_factory=dict)
    protocol_stack: list[str] = Field(default_factory=list)
    validation_rules: Dict[str, Any] = Field(default_factory=dict)

class ValidatorTool(BaseTool):
    name = "packet_validator"
    description = "3层验证引擎"
    args_schema: Type[BaseModel] = ValidatorArgs

    def _run(self, **kwargs) -> Dict[str, Any]:
        errors = []
        warnings = []
        
        # 简单验证逻辑
        packet_fields = kwargs.get("packet_fields", {})
        validation_rules = kwargs.get("validation_rules", {})
        
        for proto_name, rules in validation_rules.items():
            if proto_name not in packet_fields:
                continue
            fields = packet_fields[proto_name]
            for field_name, field_rules in rules.items():
                if field_name not in fields:
                    continue
                value = fields[field_name]
                
                if "min" in field_rules and int(value) < field_rules["min"]:
                    errors.append(f"[{proto_name}] {field_name} 超出最小值: {value} < {field_rules['min']}")
                if "max" in field_rules and int(value) > field_rules["max"]:
                    errors.append(f"[{proto_name}] {field_name} 超出最大值: {value} > {field_rules['max']}")
                if "fixed" in field_rules and int(value) != field_rules["fixed"]:
                    warnings.append(f"[{proto_name}] {field_name} 固定值应为 {field_rules['fixed']}")

        result = {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

        if result["is_valid"]:
            logger.info("✅ 验证通过")
        else:
            logger.error(f"❌ 验证失败: {errors}")
        for w in warnings:
            logger.warning(f"⚠️  {w}")

        return result