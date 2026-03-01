import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from config.logging import setup_logging
logger = setup_logging()

from config.settings import settings
from config.constants import APP_NAME, APP_VERSION
from engine.packet_engine import PacketGenEngine

def main():

    """
    主函数，程序入口点
    负责初始化报文生成引擎、处理用户输入、展示结果等主要流程
    """
    print("="*80)  # 打印分隔线
    print(f"🚀 {APP_NAME} v{APP_VERSION}")  # 打印应用名称和版本
    print("="*80)

    settings.print_config_summary()  # 打印配置摘要

    try:
        # 尝试创建报文生成引擎实例
        engine = PacketGenEngine()
    except Exception as e:
        # 如果引擎初始化失败，记录错误并返回
        logger.error(f"引擎初始化失败: {e}", exc_info=True)
        return

    # 创建新的会话并获取会话ID
    session_id = engine.session_manager.create_session()
    print(f"\n💡 会话ID: {session_id}")  # 显示会话ID
    print("💡 提示: 输入 'q' 退出, 'history' 查看历史")  # 显示操作提示

    while True:
        print("\n" + "-"*80)  # 打印分隔线
        user_input = input("请输入报文需求: ").strip()  # 获取用户输入并去除首尾空格
        
        # 处理退出命令
        if user_input.lower() in ["q", "quit", "exit"]:
            logger.info("用户退出")  # 记录用户退出信息
            print("系统退出")
            break
            
        # 处理历史记录查看命令
        if user_input.lower() == "history":
            session = engine.session_manager.get_session(session_id)
            if session:
                print(f"\n📜 历史记录 ({len(session.history)}条):")
                # 遍历并显示历史记录
                for i, entry in enumerate(session.history, 1):
                    print(f"{i}. [{entry['timestamp']}] {entry['type']}: {entry.get('user_input', '')}")
            continue
            
        # 如果用户输入为空，提示重新输入
        if not user_input:
            print("请输入有效需求")
            continue

        try:
            # 执行报文生成
            result = engine.run(user_input, session_id)
            
            print("\n" + "="*60)
            print("🎉 执行完成！")  # 显示执行成功信息
            print(f"📁 pcap文件: {result['pcap_path']}")  # 显示生成的pcap文件路径
            
            # 如果LLLM生成失败，显示警告信息
            if not result.get("llm_success", True):
                print(f"⚠️  提示: LLM生成失败，使用了降级模板")
            
            print("\n📊 报文详情:")
            result["packet"].show()  # 显示报文详情
            
            # 如果有验证警告，显示警告信息
            val_result = result.get("validate_result", {})
            if val_result.get("warnings"):
                print(f"\n⚠️  警告:")
                for w in val_result["warnings"]:
                    print(f"  - {w}")
                    
        except Exception as e:
            # 处理执行过程中的异常
            print(f"\n❌ 失败: {e}")
            print("💡 建议: 检查需求描述或Skill定义")

if __name__ == "__main__":
    main()