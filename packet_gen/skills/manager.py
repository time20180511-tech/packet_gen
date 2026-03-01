import os
import json
import time
from typing import List, Dict, Any, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import logging

logger = logging.getLogger(__name__)

from .base import BaseSkill, SkillMetadata

class ProtocolSkill(BaseSkill):
    def __init__(self, skill_file_path: str):
        self.file_path = skill_file_path
        self.last_modified = os.path.getmtime(skill_file_path)
        self._load_from_file()

    def _load_from_file(self):
        with open(self.file_path, "r", encoding="utf-8") as f:
            skill_data = json.load(f)
        
        self._metadata = SkillMetadata(
            skill_name=skill_data["skill_name"],
            description=skill_data["description"],
            trigger_keywords=skill_data.get("trigger_keywords", []),
            version=skill_data.get("version", "1.0.0"),
            is_combo=skill_data.get("is_combo", False)
        )
        self._protocol_definition = skill_data.get("protocol")
        self._combo_stack = skill_data.get("combo_protocol_stack")
        self.default_hint = skill_data.get("default_hint", "")
        self.validation_rules = skill_data.get("validation_rules", {})

    def reload(self):
        current_mtime = os.path.getmtime(self.file_path)
        if current_mtime > self.last_modified:
            logger.info(f"重新加载Skill: {self.metadata.skill_name}")
            self._load_from_file()
            self.last_modified = current_mtime

    @property
    def metadata(self) -> SkillMetadata:
        return self._metadata

    @property
    def protocol_definition(self) -> Optional[Dict[str, Any]]:
        return self._protocol_definition

    @property
    def combo_stack(self) -> Optional[List[str]]:
        return self._combo_stack

    def match(self, user_input: str) -> bool:
        input_lower = user_input.lower()
        return any(kw.lower() in input_lower for kw in self.metadata.trigger_keywords)

    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        context["matched_skills"].append(self)
        if self.metadata.is_combo and self.combo_stack:
            context["combo_protocol_stack"] = self.combo_stack
        if self.protocol_definition:
            context["protocol_defs"][self.protocol_definition["name"]] = self.protocol_definition
            context["validation_rules"].update(self.validation_rules)
        return context

class SkillFileHandler(FileSystemEventHandler):
    def __init__(self, manager):
        self.manager = manager

    def on_modified(self, event):
        if not event.is_directory and event.src_path.endswith(".json"):
            logger.info(f"检测到Skill变更: {event.src_path}")
            self.manager._reload_skill_by_path(event.src_path)

    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith(".json"):
            logger.info(f"检测到新Skill: {event.src_path}")
            self.manager._load_single_skill(event.src_path)

class SkillManager:
    def __init__(self, skills_library_dir: str, hot_reload: bool = True):
        self.skills_library_dir = skills_library_dir
        self.hot_reload = hot_reload
        self.registered_skills: Dict[str, ProtocolSkill] = {}
        
        self._load_all_skills()
        
        if hot_reload:
            self._start_watcher()

    def _load_all_skills(self):
        if not os.path.exists(self.skills_library_dir):
            os.makedirs(self.skills_library_dir)
            logger.warning(f"创建Skill目录: {self.skills_library_dir}")
            return

        for filename in os.listdir(self.skills_library_dir):
            if filename.endswith(".json"):
                self._load_single_skill(os.path.join(self.skills_library_dir, filename))

    def _load_single_skill(self, file_path: str):
        try:
            skill = ProtocolSkill(file_path)
            self.registered_skills[skill.metadata.skill_name] = skill
            logger.info(f"注册Skill: {skill.metadata.skill_name}")
        except Exception as e:
            logger.error(f"加载Skill失败 {file_path}: {e}")

    def _reload_skill_by_path(self, file_path: str):
        for name, skill in self.registered_skills.items():
            if skill.file_path == file_path:
                skill.reload()
                break

    def _start_watcher(self):
        observer = Observer()
        observer.schedule(SkillFileHandler(self), self.skills_library_dir, recursive=False)
        observer.start()
        self.observer = observer
        logger.info("Skill热加载监听器已启动")

    def match_skills(self, user_input: str) -> List[ProtocolSkill]:
        matched = []
        input_lower = user_input.lower()
        for skill in self.registered_skills.values():
            if skill.match(user_input):
                matched.append(skill)
        return matched

    def get_skill(self, name: str) -> Optional[ProtocolSkill]:
        return self.registered_skills.get(name)