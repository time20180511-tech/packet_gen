import logging
import sys
from pathlib import Path
from config.settings import settings
from config.constants import APP_NAME

def setup_logging():
    root_logger = logging.getLogger()
    
    if root_logger.handlers:
        return root_logger

    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    root_logger.setLevel(logging.DEBUG)

    console_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%H:%M:%S"
    )
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(max(log_level, logging.INFO))
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    log_dir = Path(__file__).resolve().parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)
    debug_log_file = log_dir / "debug.log"
    
    file_handler = logging.FileHandler(debug_log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)

    for module in ["llm", "skills", "tools", "validation", "engine", "pipeline"]:
        logging.getLogger(module).setLevel(logging.DEBUG)

    print(f"💡 调试日志: {debug_log_file}")
    return root_logger