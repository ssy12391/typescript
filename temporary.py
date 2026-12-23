# encoding=utf-8
# ============================= 导内置库和第三方库 =========================================
# region
import sys, os
from urllib.parse import quote, unquote

# endregion
# ============================= 导内自定义包或者模块 ========================================
# region
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from python_tools import tools_of_Python, SOURCE_PATH, SOURCE_DOCUMENTS_PATH

# endregion
# =================================== 全局常量 ==============================================
# region

SOURCE_PATH: str = (
    r"D:\OneDrive\文档\轻量化编程软件依赖工具和临时思路\Git 程序使用教材（程序员工程化版本）.md"
)
# endregion
# =================================== 全局变量 ==============================================
# region

# endregion
# =================================== 主程序 ==============================================
# region


tools_of_Python.transfer_markdown_to_other_format(
    source_path=SOURCE_PATH,
    format="docx",
)


# endregion
# =================================== 单元测试例  ==========================================\
# region
if __name__ == "__main__":
    pass
# endregion
