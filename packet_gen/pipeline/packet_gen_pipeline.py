from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

from .base import BasePipeline, BasePipelineStep

class InputParseStep(BasePipelineStep):
    step_name = "input_parse"

    def __init__(self, skill_manager):
        self.skill_manager = skill_manager

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        user_input = context["user_input"]
        logger.info(f"处理用户输入: {user_input}")
        
        context["matched_skills"] = []
        context["protocol_defs"] = {}
        context["validation_rules"] = {}
        
        matched_skills = self.skill_manager.match_skills(user_input)
        for skill in matched_skills:
            context = skill.execute(context)
        
        base_prompt = f"""你是交换芯片报文生成专家。
用户需求: {user_input}

可用协议:
- 标准协议: Ethernet, IP, TCP, UDP, ARP
- 芯片私有协议: {[s.metadata.skill_name for s in matched_skills]}
"""
        if "combo_protocol_stack" in context:
            base_prompt += f"\n推荐协议栈: {context['combo_protocol_stack']}"
        
        context["llm_prompt"] = base_prompt
        return context

class LLMGenerateStep(BasePipelineStep):
    step_name = "llm_generate"

    def __init__(self, llm_client):
        self.llm_client = llm_client

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        prompt = context["llm_prompt"]
        try:
            llm_result = self.llm_client.invoke_with_structured_output(prompt)
            context.update(llm_result)
            context["llm_success"] = True
        except Exception as e:
            logger.warning(f"LLM生成失败: {e}")
            context["llm_success"] = False
            context["llm_error"] = str(e)
        return context

class DefaultValueFillStep(BasePipelineStep):
    step_name = "default_value_fill"

    def __init__(self, filler):
        self.filler = filler

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        filled_fields = self.filler.run(
            protocol_stack=context.get("protocol_stack", []),
            packet_fields=context.get("packet_fields", {})
        )
        context["packet_fields"] = filled_fields
        context["default_value_filled"] = True
        return context

class PacketBuildStep(BasePipelineStep):
    step_name = "packet_build"

    def __init__(self, packet_builder):
        self.packet_builder = packet_builder

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        packet = self.packet_builder.run(context=context)
        context["packet"] = packet
        return context

class PacketValidateStep(BasePipelineStep):
    step_name = "packet_validate"

    def __init__(self, validator):
        self.validator = validator

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        validate_result = self.validator.run(context=context)
        context["validate_result"] = validate_result
        
        if not validate_result["is_valid"]:
            raise ValueError(f"验证失败: {'; '.join(validate_result['errors'])}")
        return context

class PcapWriteStep(BasePipelineStep):
    step_name = "pcap_write"

    def __init__(self, pcap_writer):
        self.pcap_writer = pcap_writer

    def run(self, context: Dict[str, Any]) -> Dict[str, Any]:
        pcap_path = self.pcap_writer.run(context=context)
        context["pcap_path"] = pcap_path
        return context

class PacketGenPipeline(BasePipeline):
    pipeline_name = "chip_packet_generation_pipeline"

    def __init__(
        self,
        llm_client,
        skill_manager,
        packet_builder,
        validator,
        pcap_writer,
        default_filler
    ):
        self._steps = [
            InputParseStep(skill_manager),
            LLMGenerateStep(llm_client),
            DefaultValueFillStep(default_filler),
            PacketBuildStep(packet_builder),
            PacketValidateStep(validator),
            PcapWriteStep(pcap_writer)
        ]

    @property
    def steps(self):
        return self._steps