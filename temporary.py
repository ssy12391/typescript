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
    "file:///D:/%E6%9C%97%E7%9F%A5%E6%B2%83%E5%B0%94%E6%B2%83%E7%BD%91%E7%BB%9C%E6%8A%95%E8%AF%89%E4%BE%B5%E6%9D%83%E8%AE%B0%E5%BD%95%E6%9D%90%E6%96%99%E5%A4%87%E4%BB%BD/%E6%B2%83%E5%B0%94%E6%B2%83%E6%B1%BD%E8%BD%A6%E5%B7%A5%E5%8E%82%E7%9B%B8%E5%85%B3%E8%88%86%E6%83%85%E4%B8%93%E6%8A%A5_20261222_10%E7%82%B9.pdf"
)

# endregion
# =================================== 全局变量 ==============================================
# region
source_path: str = unquote(string=SOURCE_PATH.replace("file:///", ""))

# endregion
# =================================== 主程序 ==============================================
# region


result=tools_of_Python.transfer_file_into_markdown_format(source_path=source_path,save_path="")

    

# endregion
# =================================== 单元测试例  ==========================================\
# region
if __name__ == "__main__":
    pass
# endregion
