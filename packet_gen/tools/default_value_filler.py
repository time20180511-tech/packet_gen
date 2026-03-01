from typing import Dict, Any, Type, List
from pydantic import BaseModel, Field
import random
import logging

logger = logging.getLogger(__name__)

from .base import BaseTool

class DefaultValueFillerArgs(BaseModel):
    protocol_stack: list[str] = Field(description="协议栈")
    packet_fields: Dict[str, Any] = Field(description="部分字段")

class DefaultValueFillerTool(BaseTool):
    name = "default_value_filler"
    description = "智能填充默认值"
    args_schema: Type[BaseModel] = DefaultValueFillerArgs

    def __init__(self):
        self.default_mac = "00:0c:29:12:34:56"
        self.default_bcast_mac = "ff:ff:ff:ff:ff:ff"
        self.default_ip_pool = ["192.168.1.1", "192.168.1.2", "10.0.0.1", "10.0.0.2"]

    def _fill_ethernet(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        if "src" not in fields:
            fields["src"] = self.default_mac
            logger.info(f"  [填充] Ethernet.src = {fields['src']}")
        if "dst" not in fields:
            fields["dst"] = self.default_bcast_mac
            logger.info(f"  [填充] Ethernet.dst = {fields['dst']}")
        return fields

    def _fill_arp(self, fields: Dict[str, Any], ether_fields: Dict[str, Any]) -> Dict[str, Any]:
        if "hw_type" not in fields: fields["hw_type"] = 1
        if "proto_type" not in fields: fields["proto_type"] = 0x0800
        if "hw_len" not in fields: fields["hw_len"] = 6
        if "proto_len" not in fields: fields["proto_len"] = 4
        if "op" not in fields:
            fields["op"] = 1
            logger.info(f"  [填充] ARP.op = 1 (请求)")
        if "hwsrc" not in fields:
            fields["hwsrc"] = ether_fields.get("src", self.default_mac)
        if "hwdst" not in fields:
            fields["hwdst"] = "00:00:00:00:00:00"
        return fields

    def _fill_ip(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        if "version" not in fields: fields["version"] = 4
        if "ihl" not in fields: fields["ihl"] = 5
        if "ttl" not in fields:
            fields["ttl"] = 64
            logger.info(f"  [填充] IP.ttl = 64")
        if "proto" not in fields: fields["proto"] = 6
        if "src" not in fields:
            fields["src"] = self.default_ip_pool[0]
            logger.info(f"  [填充] IP.src = {fields['src']}")
        if "dst" not in fields:
            fields["dst"] = self.default_ip_pool[1]
            logger.info(f"  [填充] IP.dst = {fields['dst']}")
        return fields

    def _fill_tcp_udp(self, proto_name: str, fields: Dict[str, Any]) -> Dict[str, Any]:
        if "sport" not in fields:
            fields["sport"] = random.randint(10240, 65535)
            logger.info(f"  [填充] {proto_name}.sport = {fields['sport']}")
        if "dport" not in fields:
            fields["dport"] = 80
            logger.info(f"  [填充] {proto_name}.dport = 80")
        
        if proto_name == "TCP":
            if "seq" not in fields: fields["seq"] = random.randint(1000000, 9999999)
            if "ack" not in fields: fields["ack"] = 0
            if "dataofs" not in fields: fields["dataofs"] = 5
            if "flags" not in fields:
                fields["flags"] = "S"
                logger.info(f"  [填充] TCP.flags = S (SYN)")
            if "window" not in fields: fields["window"] = 8192
        
        return fields

    def _fill_chip_stacking(self, fields: Dict[str, Any]) -> Dict[str, Any]:
        if "magic" not in fields:
            fields["magic"] = 43981
            logger.info(f"  [填充] ChipStacking.magic = 0xABCD")
        if "version" not in fields: fields["version"] = 1
        if "src_chip" not in fields:
            fields["src_chip"] = 1
            logger.info(f"  [填充] ChipStacking.src_chip = 1")
        if "dst_chip" not in fields:
            fields["dst_chip"] = 2
            logger.info(f"  [填充] ChipStacking.dst_chip = 2")
        if "inner_vlan" not in fields:
            fields["inner_vlan"] = 1
            logger.info(f"  [填充] ChipStacking.inner_vlan = 1")
        return fields

    def _run(self, protocol_stack: List[str], packet_fields: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        logger.info("🤖 开始智能填充默认值...")
        filled = packet_fields.copy()

        for proto_name in protocol_stack:
            if proto_name not in filled:
                filled[proto_name] = {}
            fields = filled[proto_name]

            if proto_name in ["Ether", "Ethernet"]:
                filled[proto_name] = self._fill_ethernet(fields)
            elif proto_name == "ARP":
                filled[proto_name] = self._fill_arp(fields, filled.get("Ether", filled.get("Ethernet", {})))
            elif proto_name == "IP":
                filled[proto_name] = self._fill_ip(fields)
            elif proto_name in ["TCP", "UDP"]:
                filled[proto_name] = self._fill_tcp_udp(proto_name, fields)
            elif "ChipStacking" in proto_name or "chip" in proto_name.lower():
                filled[proto_name] = self._fill_chip_stacking(fields)

        logger.info("✅ 默认值填充完成")
        return filled