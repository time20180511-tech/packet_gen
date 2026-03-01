import uuid
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class Session:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.created_at = datetime.now()
        self.history: list[Dict[str, Any]] = []
        self.context: Dict[str, Any] = {}

    def add_history(self, entry: Dict[str, Any]):
        entry["timestamp"] = datetime.now().isoformat()
        self.history.append(entry)

class SessionManager:
    def __init__(self):
        self.sessions: Dict[str, Session] = {}
        logger.info("会话管理器初始化完成")

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())[:8]
        self.sessions[session_id] = Session(session_id)
        logger.info(f"创建会话: {session_id}")
        return session_id

    def get_session(self, session_id: str) -> Optional[Session]:
        return self.sessions.get(session_id)