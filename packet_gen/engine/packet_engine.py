from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

from config.settings import settings
from llm.deepseek_client import DeepSeekClient
from skills.manager import SkillManager
from tools.packet_builder_tool import PacketBuilderTool
from tools.validator_tool import ValidatorTool
from tools.pcap_writer_tool import PcapWriterTool
from tools.default_value_filler import DefaultValueFillerTool
from pipeline.packet_gen_pipeline import PacketGenPipeline
from session.manager import SessionManager

class PacketGenEngine:
    def __init__(self):
        self.llm_client = DeepSeekClient()
        self.skill_manager = SkillManager(settings.skills_library_dir, hot_reload=settings.skill_hot_reload)
        self.packet_builder = PacketBuilderTool()
        self.validator = ValidatorTool()
        self.pcap_writer = PcapWriterTool()
        self.default_filler = DefaultValueFillerTool()
        self.session_manager = SessionManager()

        self.pipeline = PacketGenPipeline(
            llm_client=self.llm_client,
            skill_manager=self.skill_manager,
            packet_builder=self.packet_builder,
            validator=self.validator,
            pcap_writer=self.pcap_writer,
            default_filler=self.default_filler
        )
        logger.info("报文生成引擎初始化完成")

    def run(self, user_input: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        if not session_id:
            session_id = self.session_manager.create_session()
        
        session = self.session_manager.get_session(session_id)
        if not session:
            raise ValueError(f"无效会话: {session_id}")

        init_context = {
            "user_input": user_input,
            "session_id": session_id,
            "validation_rules": {}
        }

        try:
            result = self.pipeline.run(init_context)
            session.add_history({
                "type": "success",
                "user_input": user_input,
                "pcap_path": result.get("pcap_path")
            })
            return result
        except Exception as e:
            session.add_history({
                "type": "error",
                "user_input": user_input,
                "error": str(e)
            })
            logger.error(f"引擎执行失败: {e}", exc_info=True)
            raise