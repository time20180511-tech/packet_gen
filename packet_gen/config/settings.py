from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Dict, Any, List
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE_PATH = PROJECT_ROOT / ".env"

class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE_PATH),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    deepseek_api_base: str = "http://localhost:8000/v1"
    deepseek_api_key: str = ""
    deepseek_model_name: str = "deepseek-chat"
    deepseek_temperature: float = 0.1
    deepseek_max_tokens: int = 4096
    deepseek_timeout: int = 120
    deepseek_max_retries: int = 3

    skills_library_dir: str = str(PROJECT_ROOT / "skills" / "library")
    pcap_output_dir: str = str(PROJECT_ROOT / "pcap_output")

    log_level: str = "INFO"
    skill_hot_reload: bool = True

    scapy_builtin_protocols: Dict[str, str] = {
        "Ethernet": "scapy.all.Ether",
        "Ether": "scapy.all.Ether",
        "IP": "scapy.all.IP",
        "TCP": "scapy.all.TCP",
        "UDP": "scapy.all.UDP",
        "ARP": "scapy.all.ARP",
        "ICMP": "scapy.all.ICMP",
        "DHCP": "scapy.all.DHCP",
        "BOOTP": "scapy.all.BOOTP",
        "Dot1Q": "scapy.all.Dot1Q",
        "Raw": "scapy.all.Raw"
    }

    def print_config_summary(self):
        print("="*60)
        print(f"  {APP_NAME} v{APP_VERSION}")
        print("="*60)
        print(f"📁 .env 文件: {ENV_FILE_PATH}")
        print(f"🔑 API Base: {self.deepseek_api_base}")
        print(f"🔑 API Key: {'***' if self.deepseek_api_key else '未设置'}")
        print(f"📚 Skills 目录: {self.skills_library_dir}")
        print("="*60)

settings = AppSettings()