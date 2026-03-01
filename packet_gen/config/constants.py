APP_NAME = "ChipPacketGen"
APP_VERSION = "2.3.0"

VALIDATION_LEVELS = ["syntax", "protocol", "chip"]

OUTPUT_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "pcap_filename": {"type": "string"},
        "protocol_stack": {"type": "array", "items": {"type": "string"}},
        "packet_fields": {"type": "object"}
    },
    "required": ["pcap_filename", "protocol_stack", "packet_fields"]
}

FEW_SHOT_EXAMPLES = {
    "correct": {
        "description": "正确的ChipStacking+ARP报文示例",
        "example": {
            "pcap_filename": "stacking_arp.pcap",
            "protocol_stack": ["Ethernet", "ChipStacking", "ARP"],
            "packet_fields": {
                "Ethernet": {"src": "00:0c:29:12:34:56", "dst": "ff:ff:ff:ff:ff:ff"},
                "ChipStacking": {"magic": 43981, "src_chip": 1, "dst_chip": 2, "inner_vlan": 100},
                "ARP": {"op": 1, "psrc": "192.168.1.1", "pdst": "192.168.1.2"}
            }
        }
    }
}