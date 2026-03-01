from typing import Dict, Any, Type, Optional
from pydantic import BaseModel, Field
from scapy.all import Packet, bind_layers
from scapy.fields import *
from scapy.packet import Packet as ScapyPacket
import importlib
import logging

logger = logging.getLogger(__name__)

from .base import BaseTool
from config.settings import settings

class PacketBuilderArgs(BaseModel):
    protocol_stack: list[str] = Field(description="协议栈列表")
    packet_fields: Dict[str, Any] = Field(description="各层字段配置")
    protocol_defs: Dict[str, Any] = Field(default_factory=dict, description="Skill协议定义")

class PacketBuilderTool(BaseTool):
    name = "packet_builder"
    description = "构建混合协议栈报文，scapy优先+Skill扩展"
    args_schema: Type[BaseModel] = PacketBuilderArgs

    def __init__(self):
        self.dynamic_protocols: Dict[str, Type[ScapyPacket]] = {}
        self.scapy_protocols: Dict[str, Type[ScapyPacket]] = {}
        self._init_scapy_protocols()

    def _init_scapy_protocols(self):
        for proto_name, import_path in settings.scapy_builtin_protocols.items():
            try:
                module_path, class_name = import_path.rsplit(".", 1)
                module = importlib.import_module(module_path)
                self.scapy_protocols[proto_name] = getattr(module, class_name)
            except Exception as e:
                logger.warning(f"加载Scapy协议失败 {proto_name}: {e}")
        logger.info(f"Scapy协议初始化完成: {len(self.scapy_protocols)}个")

    def _create_dynamic_protocol(self, proto_def: Dict[str, Any]) -> Type[ScapyPacket]:
        FIELD_TYPE_MAP = {
            "byte": ByteField, "short": ShortField, "int": IntField,
            "xbyte": XByteField, "xshort": XShortField, "xint": XIntField,
            "bit": BitField, "flags": FlagsField, "string": StrField
        }

        proto_name = proto_def["name"]
        if proto_name in self.dynamic_protocols:
            return self.dynamic_protocols[proto_name]

        attrs = {"name": proto_name}
        fields_desc = []

        for field_def in proto_def["fields"]:
            fname = field_def["name"]
            ftype = field_def["type"].lower()
            fdefault = field_def.get("default", 0)

            if ftype == "bit":
                field = BitField(fname, fdefault, field_def.get("size", 8))
            elif ftype == "flags":
                field = FlagsField(fname, fdefault, field_def.get("size", 8), field_def.get("names", {}))
            elif ftype == "string":
                if isinstance(fdefault, str):
                    fdefault = fdefault.encode()
                field = StrField(fname, fdefault)
            else:
                field_cls = FIELD_TYPE_MAP.get(ftype, ByteField)
                field = field_cls(fname, fdefault)
            
            fields_desc.append(field)

        attrs["fields_desc"] = fields_desc
        proto_cls = type(proto_name, (ScapyPacket,), attrs)
        self.dynamic_protocols[proto_name] = proto_cls
        globals()[proto_name] = proto_cls

        bind_to = proto_def.get("bind_to")
        bind_port = proto_def.get("bind_port")
        ethertype = proto_def.get("ethertype")
        
        if bind_to and bind_to in self.scapy_protocols:
            lower_cls = self.scapy_protocols[bind_to]
            if bind_port:
                bind_layers(lower_cls, proto_cls, dport=bind_port)
                bind_layers(lower_cls, proto_cls, sport=bind_port)
            elif ethertype:
                bind_layers(lower_cls, proto_cls, type=ethertype)
            else:
                bind_layers(lower_cls, proto_cls)
        
        logger.debug(f"动态协议注册: {proto_name}")
        return proto_cls

    def _run(self, protocol_stack: list[str], packet_fields: Dict[str, Any], protocol_defs: Dict[str, Any], **kwargs) -> Any:
        for proto_name, proto_def in protocol_defs.items():
            if proto_name not in self.scapy_protocols and proto_name not in self.dynamic_protocols:
                self._create_dynamic_protocol(proto_def)

        packet = None
        for proto_name in protocol_stack:
            proto_cls = self.scapy_protocols.get(proto_name) or self.dynamic_protocols.get(proto_name)
            if not proto_cls:
                raise ValueError(f"不支持的协议: {proto_name}")

            fields = packet_fields.get(proto_name, {})
            
            if proto_name == "Raw" and "load" in fields:
                if isinstance(fields["load"], str):
                    fields["load"] = fields["load"].encode()

            layer = proto_cls(**fields)
            packet = layer if packet is None else packet / layer
            logger.debug(f"构建协议层: {proto_name}")

        logger.info(f"报文构建完成: {len(protocol_stack)}层")
        return packet