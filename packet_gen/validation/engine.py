from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class ValidationEngine:
    def __init__(self):
        logger.info("验证引擎初始化完成")

    def validate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        errors = []
        warnings = []
        
        packet_fields = context.get("packet_fields", {})
        validation_rules = context.get("validation_rules", {})
        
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

        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }