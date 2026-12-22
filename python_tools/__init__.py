# encoding=utf-8
# encoding=utf-8
r"""# 包说明：python_tools —— 文档格式转换与文件归档工具集

`python_tools` 是底层工具包：把交付中反复手做的
格式转换、文件复制、归档压缩等动作固化成可复用函数，供其他脚本按需 import 调用。
本包暂时没有可执行入口，目前所有函数都在子模块 `tools_of_Python` 中实现。

## 包结构

```plain text
python_tools/
├── __init__.py          # 本文件：包级 docstring + 两个全局路径常量
└── tools_of_Python.py    # 6 个工具函数的实现（签名、参数、已知问题见其模块 docstring）
```

## 包级常量（由 __init__.py 定义并导出）

- `SOURCE_DOCUMENTS_PATH: str` —— 物料备份目录的绝对路径，当前固定为
  `r"D:\朗知沃尔沃网络投诉侵权记录材料备份\2026年315项目验收物料"`。
  目前仅作为备份目录记录，未被任何函数引用。
- `SOURCE_PATH: str` —— 默认源文件路径，同时作为
  `transfer_markdown_to_other_format` 与 `transfer_file_into_markdown_format`
  的默认入参；仅为占位默认值，实际调用请显式传入。

两个常量在 `tools_of_Python.py` 中通过 `from python_tools import ...` 引入后直接使用，
该子模块自身的「全局常量」区为空，不会再次赋值。

## 子模块 `tools_of_Python` 函数清单

| 分类 | 函数 | 作用 | 返回 |
| :---: | :---: | :---: | :---: |
| 格式转换 | `transfer_markdown_to_other_format` | Markdown → docx / pdf / html（基于 pypandoc） | `dict` 或 `None` |
| 格式转换 | `transfer_file_into_markdown_format` | PDF / Office / HTML / 图片等 → Markdown（基于 markitdown） | `dict`（始终返回） |
| 文件复制 | `copy_file` | 复制单个文件到指定路径 | `dict`（始终返回） |
| 文件复制 | `copy_files` | 整目录递归复制，支持忽略规则与覆盖同名目录 | `None` |
| 归档压缩 | `make_archive` | 将目录打包为 zip / tar 等压缩包 | `None` |
| 归档压缩 | `extract_files_from_archive_with_document` | 将压缩包解压到目标目录 | `None` |

## 依赖

- 第三方（由子模块引入，`__init__.py` 本身零依赖）：
  - `pypandoc` —— 需本机装有 pandoc 可执行程序，缺失时转换函数打印报错后返回 None；
      可用 `pypandoc.download_pandoc()` 或 `winget install pandoc` 安装。
  - `markitdown` —— 提供 `MarkItDown` / `DocumentConverterResult`；
      建议 `pip install "markitdown[all]"`，否则部分格式会报缺依赖。
- 自定义模块：无。本包是项目内其他脚本的依赖方，自身不依赖项目内其他自定义模块。

## 使用方式

调用方需保证本包所在目录的__上级目录__在 `sys.path` 中（调用脚本放在上级目录时通常默认满足），然后：

```python
    from python_tools import SOURCE_DOCUMENTS_PATH, SOURCE_PATH
    from python_tools.tools_of_Python import (
        transfer_markdown_to_other_format,
        transfer_file_into_markdown_format,
        copy_file,
        copy_files,
        make_archive,
        extract_files_from_archive_with_document,
    )

    info = transfer_markdown_to_other_format(source_path="./note.md", format="docx")
    if info:
        print(info["path"])      # 输出文件绝对路径

    md = transfer_file_into_markdown_format(save_path="./报告.md", source_path=r"D:\物料\报告.pdf")
    print(md["save_path"])       # 实际落盘路径，可能与入参不同

    copy_files("*.log", src=r"D:\物料", dst=r"E:\备份", target_doucment="", dirs_exist_ok=True)
    make_archive(root_dir=r"D:\产品核心信息", base_dir=None, base_name="产品核心信息", format="zip")
```

## 注意事项

- 本包未定义 `__all__`，`from python_tools import *` 只会导出两个常量，不会导出任何函数；
  函数请显式从 `python_tools.tools_of_Python` 导入。
- 包内路径常量是 Windows 绝对路径（`D:\...`），换机器运行需同步修改。
- 多数函数失败时只 `print` 报错并返回 `None`，调用方必须判空；各函数的日志文件
  （`./errors.log`、`./报错信息.log`）与兜底输出均写在__当前工作目录__，换目录运行会分散多处。
- 具体函数的参数说明、返回值结构与已知问题，以 `tools_of_Python` 模块 docstring 为准，
  也可运行 `help(python_tools.tools_of_Python)` 查看。

"""

# ============================= 导内置库和第三方库 =========================================
# region
import sys, os

# endregion
# ============================= 导内自定义包或者模块 ========================================
# region
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# endregion
# =================================== 全局常量 ==============================================
# region
SOURCE_DOCUMENTS_PATH: str = (
    r"D:\朗知沃尔沃网络投诉侵权记录材料备份\2026年315项目验收物料"
)
SOURCE_PATH: str = "./note.md"
"""## 全局常量说明
- markdown源文件的路径

Returns:
    _type_: 字符串类型
"""


# endregion
# =================================== 全局变量 ==============================================
# region


# endregion
# =================================== 主程序 ==============================================
# region


# endregion
# =================================== 单元测试例  ==========================================\
# region
if __name__ == "__main__":

    pass
# endregion
