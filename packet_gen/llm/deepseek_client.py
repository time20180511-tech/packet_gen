import requests
import json
import re
from typing import Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import logging

logger = logging.getLogger(__name__)

from .base import BaseLLMClient
from config.settings import settings
from config.constants import OUTPUT_JSON_SCHEMA, FEW_SHOT_EXAMPLES

class DeepSeekClient(BaseLLMClient):
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            "api_base": settings.deepseek_api_base,
            "api_key": settings.deepseek_api_key,
            "model_name": settings.deepseek_model_name,
            "temperature": settings.deepseek_temperature,
            "max_tokens": settings.deepseek_max_tokens,
            "timeout": settings.deepseek_timeout,
            "max_retries": settings.deepseek_max_retries
        }
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config['api_key']}"
        }
        logger.info(f"DeepSeek初始化完成: {self.config['api_base']}")

    @retry(
        stop=stop_after_attempt(settings.deepseek_max_retries),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException,)),
        reraise=True
    )
    def _call_api(self, payload: Dict[str, Any]) -> str:
        logger.debug("调用 DeepSeek API...")
        resp = requests.post(
            f"{self.config['api_base']}/chat/completions",
            headers=self.headers,
            json=payload,
            timeout=self.config["timeout"]
        )
        resp.raise_for_status()
        logger.debug("DeepSeek API 调用成功")
        return resp.json()["choices"][0]["message"]["content"]

    def invoke(self, prompt: str, **kwargs) -> str:
        try:
            logger.info("开始调用 DeepSeek 模型...")
            payload = {
                "model": self.config["model_name"],
                "messages": [{"role": "user", "content": prompt}],
                "temperature": kwargs.get("temperature", self.config["temperature"]),
                "max_tokens": kwargs.get("max_tokens", self.config["max_tokens"]),
                "stream": False
            }
            result = self._call_api(payload)
            logger.info("DeepSeek 调用成功")
            return result
        except Exception as e:
            logger.error(f"DeepSeek 调用失败: {str(e)}", exc_info=True)
            raise

    def build_enhanced_prompt(self, base_prompt: str) -> str:
        enhanced = f"""{base_prompt}

⚠️  【强制约束】
1. 必须严格使用匹配到的Skill协议定义
2. 禁止修改Skill中的固定字段
3. 禁止新增Skill中没有的字段

📚 【正确示例】
{FEW_SHOT_EXAMPLES['correct']['description']}:
{json.dumps(FEW_SHOT_EXAMPLES['correct']['example'], indent=2, ensure_ascii=False)}

⚠️  【输出要求】
严格按JSON格式输出，无其他文本:
{json.dumps(OUTPUT_JSON_SCHEMA, indent=2, ensure_ascii=False)}
"""
        logger.debug("增强Prompt构建完成")
        return enhanced

    def invoke_with_structured_output(self, prompt: str, schema: Dict[str, Any] = None, **kwargs) -> Dict[str, Any]:
        schema = schema or OUTPUT_JSON_SCHEMA
        enhanced_prompt = self.build_enhanced_prompt(prompt)
        
        try:
            raw_result = self.invoke(enhanced_prompt, **kwargs)
            json_match = re.search(r"\{[\s\S]*\}", raw_result)
            if not json_match:
                raise ValueError("未找到有效JSON")
            return json.loads(json_match.group())
        except Exception as e:
            logger.warning(f"结构化输出失败，触发降级: {str(e)}")
            return self._fallback_generate()

    def _fallback_generate(self) -> Dict[str, Any]:
        logger.warning("使用降级模板生成")
        return {
            "pcap_filename": "fallback_packet.pcap",
            "protocol_stack": ["Ethernet", "IP", "TCP"],
            "packet_fields": {
                "Ethernet": {"src": "00:0c:29:12:34:56", "dst": "00:0c:29:aa:bb:cc"},
                "IP": {"src": "192.168.1.1", "dst": "192.168.1.2"},
                "TCP": {"sport": 10240, "dport": 80}
            }
        }