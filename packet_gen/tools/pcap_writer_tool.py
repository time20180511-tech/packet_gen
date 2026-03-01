import os
from typing import Type
from pydantic import BaseModel, Field
from scapy.all import wrpcap
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

from .base import BaseTool
from config.settings import settings

class PcapWriterArgs(BaseModel):
    packet: Any = Field(description="待写入报文")
    pcap_filename: str = Field(description="pcap文件名")

class PcapWriterTool(BaseTool):
    name = "pcap_writer"
    description = "生成pcap文件"
    args_schema: Type[BaseModel] = PcapWriterArgs

    def __init__(self):
        self.output_dir = Path(settings.pcap_output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def _run(self, packet, pcap_filename: str, **kwargs) -> str:
        file_path = str(self.output_dir / pcap_filename)
        wrpcap(file_path, [packet])
        logger.info(f"✅ pcap文件已生成: {file_path}")
        return file_path