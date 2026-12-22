# encoding=utf-8
r"""## 模块说明：文档格式转换与文件归档工具集

本模块是「315 项目验收物料」整理流程的底层工具集，把交付中反复手做的
五类动作固化成可复用函数，供其他脚本按需 import 调用。

## 功能清单

| 分类 | 函数 | 作用 | 返回 |
|:---:|:---:|:---:|:---:|
| 格式转换 | `transfer_markdown_to_other_format` | Markdown → docx / pdf / html（基于 pypandoc） | `dict` 或 `None` |
| 格式转换 | `transfer_file_into_markdown_format` | PDF / Office / HTML / 图片等 → Markdown（基于 markitdown） | `dict`（始终返回） |
| 文件复制 | `copy_file` | 复制单个文件到指定路径 | `dict`（始终返回） |
| 文件复制 | `copy_files` | 整目录递归复制，支持忽略规则与覆盖同名目录 | `None` |
| 归档压缩 | `make_archive` | 将目录打包为 zip / tar 等压缩包 | `None` |
| 归档压缩 | `extract_files_from_archive_with_document` | 将压缩包解压到目标目录 | `None` |

## 依赖

- 标准库：os、sys、shutil、datetime、typing
- 第三方：
  - pypandoc —— 需本机装有 pandoc 可执行程序，否则 `convert_file` 会抛 OSError。
    首次使用可执行 `pypandoc.download_pandoc()` 或 `winget install pandoc`。
  - markitdown —— 提供 `MarkItDown` / `DocumentConverterResult`，把 PDF、Office、HTML、
    图片等转为 Markdown 文本；建议 `pip install "markitdown[all]"`，否则部分格式会报缺依赖。
- 自定义模块：`python_tools`（提供 `SOURCE_DOCUMENTS_PATH`、`SOURCE_PATH` 两个常量，
  通过 `sys.path.append(上级目录)` 引入）。

## 全局常量

- `SOURCE_DOCUMENTS_PATH`：物料备份目录的绝对路径（当前保留备用，暂未被函数引用）
- `SOURCE_PATH`：默认源文件路径，同时作为 `transfer_markdown_to_other_format` 与
  `transfer_file_into_markdown_format` 的默认入参；仅为占位默认值，实际调用请显式传入。

## 设计约定

1. **不抛异常，打印后返回**：`transfer_markdown_to_other_format` 与 `copy_files` 在失败时只
   `print` 报错信息并返回 `None`，调用方必须自行判空，不能假定一定成功。
2. **路径一律转绝对路径**：输出路径统一经 `os.path.abspath` 处理，避免因工作目录不同
   而写到意外位置。（注：`transfer_file_into_markdown_format` 的兜底文件名是相对路径，
   落在当前工作目录，未经 abspath。）
3. **`copy_file` 无条件返回字典**：即使源文件无效也返回路径信息，是否真的复制成功
   需调用方另行校验目标文件。
4. **`transfer_file_into_markdown_format` 无条件返回字典**：写入失败时先记 `./errors.log`，
   再以兜底文件名重试；但 `finally` 中的 `return` 会吞掉 except 分支里再次抛出的异常，
   极端情况下静默返回，调用方需校验落盘文件。另外 `markitdown.convert()` 在 try 之外，
   其异常（文件不存在、格式不支持）会正常抛给调用方。

## 典型用法

info = transfer_markdown_to_other_format(source_path="./note.md", format="docx")
if info:
    print(info["path"])

md = transfer_file_into_markdown_format(save_path=None, source_path=r"D:\物料\报告.pdf")
print(md["save_path"])   # 实际落盘路径，可能与入参不同

copy_files("*.log", src=r"D:\物料", dst=r"E:\备份", target_doucment="", dirs_exist_ok=True)
make_archive(root_dir=r"D:\产品核心信息", base_dir=None, base_name="产品核心信息", format="zip")

## 注意事项

- Windows 下用文本模式读文件，`readlines()[0]` 可能带 `\r`，生成文件名时已通过
  `replace("\n", "")` 处理，但未处理 `\r`，跨平台时注意。
- `make_archive` 的默认 `format="rar"` 不被 `shutil.make_archive` 支持
  （仅支持 zip、tar、gztar、bztar、xztar），调用时请显式传 `format="zip"`。
- `transfer_file_into_markdown_format` 的 `save_path` 虽标注为 `str | None`，但**没有默认值**，
  调用时必须显式传入（可传 None 走兜底命名）。
- 向 `save_path` 传 None 会先触发一次 `open(None)` 的 TypeError，被捕获并记入 `./errors.log`，
  再走兜底写入——日志里会多一条无害的报错记录。
- `./errors.log` 与 `./报错信息.log` 均写在**当前工作目录**，换目录运行会分散多处。
- `transfer_file_into_markdown_format` 返回字典里的 `save_path` 才是真实落盘路径。
"""

# 引入内置库或者第三方库
# region
import shutil
import os, sys
from typing import Any
from pypandoc import convert_file
import datetime
from markitdown import DocumentConverterResult, MarkItDown

# endregion
# 引入自定义模块
# region
sys.path.append(os.path.dirname(p=os.path.dirname(p=__file__)))
from python_tools import SOURCE_DOCUMENTS_PATH, SOURCE_PATH

# endregion
# 全局常量
# region


# endregion
# 全局变量
# region
# endregion
# 代码正文
# region
def transfer_markdown_to_other_format(
    source_path: str = SOURCE_PATH,
    format: str = "docx",
    source_title: str = "",
    encoding: str | None = "utf-8",
    mode: str = "r",
) -> dict[str, str] | None:
    """## 将 Markdown 源文件转换为指定格式的文档（默认 docx），并返回转换结果信息。

    - 底层通过 pypandoc 调用本机 pandoc 完成转换，输出文件写入当前工作目录。
    - 输出文件名规则：
        - source_title 为空：读取源文件首行（通常是 "# 标题"），去掉
          #、%、$、换行和空格后拼接当前时间戳，形如
          「标题（2025年01月01日09时30分15秒）」；
        - source_title 非空：直接以 source_title 作为文件名。
    - 最终输出路径为 os.path.abspath(".\\<文件名>.<format>")。

    ***Args***:
        - source_path (str, optional): Markdown 源文件路径。Defaults to SOURCE_PATH.
        - format (str, optional): 目标格式，取值同 pandoc 支持的格式
            >
            > （如 "docx"、"pdf"、"html"）。Defaults to "docx".
            >
        - source_title (str, optional): 输出文件名（不含扩展名）。为空字符串时
            >
            >按源文件首行 + 时间戳自动生成。Defaults to "".
            >
        - encoding (str | None, optional): 读取源文件首行（自动生成文件名时）
            >
            >使用的编码；source_title 非空时不会用到。Defaults to "utf-8".
            >
        - mode (str, optional): 读取源文件首行时的文件打开模式；
            >
            >同样仅在自动生成文件名时生效。Defaults to "r".
            >
    ***Returns***:
        ***dict[str, str] | None***: 转换成功时返回字典，键含：
            1. "path"（输出文件绝对路径）、"resource"（源文件路径）、
            1. "format"（目标格式）。失败时打印报错信息并返回 None，
            1. 不向调用方抛出异常，调用方必须判空。

    ***Raises***:
        - 不抛出：所有异常（含 pandoc 未安装时 pypandoc 抛出的 OSError）
        - 均被捕获，仅打印后返回 None。

    ***Example***:
        ```python
        info = transfer_markdown_to_other_format("./note.md", "docx")
        if info:
            print(info["path"])
        ```

    ***Note***:
        - 依赖本机安装 `pandoc`，缺失时 `convert_file` 抛 `OSError`（被捕获后
          返回 None），可用 `pypandoc.download_pandoc()` 或 `winget` 安装。
        - 输出文件固定写到当前工作目录，不受 source_path 位置影响。
        - 时间戳格式串中的空格也会被 replace(" ", "") 移除，故最终
          文件名里不含空格。
    """

    if len(source_title) == 0:
        with open(file=source_path, mode=mode, encoding=encoding) as file:
            title: str = file.readlines()[0]
            save_title: str = (
                (
                    f"{title}（{datetime.datetime.now().strftime(r'%Y年%m月%d日 %H时%M分%S秒')}）"
                )
                .strip()
                .replace("#", "")
                .replace("%", "")
                .replace("$", "")
                .replace("\n", "")
                .replace(" ", "")
            )
            save_path: str = os.path.abspath(path=rf".\{save_title}.{format}")
    else:
        save_path: str = os.path.abspath(path=rf".\{source_title}.{format}")
    try:
        convert_file(
            source_file=source_path,
            to=format,
            outputfile=save_path,
        )
    except Exception as error:
        print(f"报错信息:{error}")
        return None
    else:
        result: dict[str, str] = {
            "path": save_path,
            "resource": source_path,
            "format": format,
        }
        return result


# result = transfer_markdown_to_other_format(
#     source_path=SOURCE_PATH,
#     format="docx",
# )
# copy文件目录
import os
import shutil
from typing import Any


def copy_file(source_file_path: str, target_file_path: str) -> dict[str, str] | Any:
    """### 复制单个文件到指定目标路径。
    - 该函数会先校验源文件路径是否存在且为一个有效文件，校验通过后
    - 使用 `shutil.copyfile` 进行复制。无论复制成功与否，函数都会返回一个
    - 包含源路径和目标路径的字典。
    Args:
        source_file_path (str): 源文件的路径（绝对路径或相对路径）。
        target_file_path (str): 目标文件的完整路径（包含文件名）。
    Returns:
        dict[str, str] | Any: 包含操作路径信息的字典，格式为：
            `{"source_file_path": source_file_path, "target_file_path": target_file_path}`。
    """
    if (
        os.path.exists(path=os.path.abspath(path=source_file_path))
        and os.path.isfile(path=os.path.abspath(path=source_file_path)) == True
    ):
        shutil.copyfile(src=source_file_path, dst=target_file_path)
    else:
        print(f"文件路径:{source_file_path}无效，无法复制文件!")
    return {
        "source_file_path": source_file_path,
        "target_file_path": target_file_path,
    }


def copy_files(
    *ignore_patterns: str,
    src: str,
    dst: str,
    target_doucment: str,
    dirs_exist_ok: bool,
) -> None:
    """### 递归复制整个目录，支持过滤特定文件以及覆盖同名目录。
    - 该函数根据传入的参数组合执行不同的复制逻辑。如果发生异常，
    - 会将报错信息打印到控制台并追加写入到 `./报错信息.log` 文件中。
    Args:
        *ignore_patterns (str): 可变参数，传入需要忽略的文件或文件夹通配符模式（如 `*.txt`）。
        src (str): 源目录路径。
        dst (str): 目标父目录路径。
        target_doucment (str): 目标子目录名称。当 `dirs_exist_ok` 为 False 且 `dst` 为 "./" 时生效。
        dirs_exist_ok (bool): 如果为 True，则允许目标目录已存在；否则目标目录必须不存在。
    Returns:
        None
    """
    try:
        print(f"{'程序开始':*^120}")
        if (
            dirs_exist_ok == False
            and os.path.exists(path=src) == True
            and os.path.isdir(s=src) == True
            and dst == "./"
            and bool(target_doucment) == True
        ):
            shutil.copytree(
                src=src,
                dst=f"{dst}/{target_doucment}",
                ignore=shutil.ignore_patterns(*ignore_patterns),
                dirs_exist_ok=dirs_exist_ok,
            )
        elif (
            dirs_exist_ok == True
            and os.path.exists(path=src) == True
            and os.path.isdir(s=src) == True
            and dst != "./"
        ):
            shutil.copytree(
                src=src,
                dst=f"{dst}",
                ignore=shutil.ignore_patterns(*ignore_patterns),
                dirs_exist_ok=dirs_exist_ok,
            )
        else:
            print("不符合条件")
    except Exception as errors:
        with open(file="./报错信息.log", encoding="utf-8", mode="a") as file:
            print(f"报错信息:\n{errors}")
            print(f"报错信息:\n{errors}", file=file)
    else:
        print(f"已复制文件目录")
    finally:
        print(f"{'程序结束':*^120}")
    return None


def make_archive(
    root_dir: str, base_dir: str | None, base_name: str, format: str = "rar"
) -> None:
    """### 创建压缩归档文件。
    - 将 `root_dir` 指定的目录打包压缩。在打包前会校验该路径是否存在，并且确保 `root_dir` 与 `base_dir` 不相同。
    Args:
        root_dir (str): 需要被压缩的源目录路径。
        base_dir (str | None): 压缩包内包含的基准目录（相对于 root_dir）。如果为 None，则只打包 root_dir 下的内容。
        base_name (str): 压缩包的输出路径及文件名（不包含扩展名）。
        format (str, optional): 压缩格式。默认值为 "rar"（注：Python 标准库默认不支持 rar，需确保已注册该格式的解压器）。
    Returns:
        None
    """
    if (
        os.path.exists(path=os.path.abspath(path=root_dir)) == True
        and root_dir != base_dir
    ):
        shutil.make_archive(
            base_dir=base_dir,
            base_name=base_name,
            format=format,
            root_dir=root_dir,
        )
    else:
        print(f"解压缩的文件目录无效!")
    return None


def extract_files_from_archive_with_document(
    filename: str, extract_dir: str, format: str | None = None
):
    """### 解压指定的归档/压缩文件到目标目录。
    - 使用 `shutil.unpack_archive` 进行解压操作。
    Args:
        filename (str): 需要解压的压缩包文件路径。
        extract_dir (str): 解压后文件存放的目标目录路径。
        format (str | None, optional): 压缩包的格式（如 "zip", "tar" 等）。
            如果为 None（默认值），则会根据文件扩展名自动推断格式。
    Returns:
        None
    """
    shutil.unpack_archive(
        filename=filename,
        extract_dir=extract_dir,
        format=format,
    )
    return None


# endregion
if __name__ == "__main__":
    # 单元测试例
    # region
    # make_archive(
    #     root_dir=r"D:\朗知沃尔沃网络投诉侵权记录材料备份\【SOW】2025年沃尔沃凸轮轴舆情专项\产品核心信息",
    #     base_dir=r"./",
    #     base_name="产品核心信息",
    #     format="zip"
    # )

    transfer_markdown_to_other_format(
        source_path="./note.md",
    )
    # endregion


def transfer_file_into_markdown_format(
    save_path: str | None = None,
    source_path: str = SOURCE_PATH,
    mode: str = "w",
    encoding: str | None = "utf-8",
):
    r"""## 将源文件（PDF / Office / HTML / 图片等）转换为 Markdown 文本并落盘为 .md 文件。

    - 底层通过 `MarkItDown`（`markitdown.convert`）完成转换，支持格式由 markitdown 决定，
      不限于 PDF（docx、pptx、xlsx、html、图片等均可）。
    - 写入成功：控制台打印「已转化文档」横幅、保存地址与保存时间。
    - 写入失败（任意异常）：把异常信息与时间戳追加写入 `./errors.log`，
      然后改用兜底文件名 `./pdf转化后的md文件（<时间戳>）.md` 重试写入一次。

    ***Args***:
    - **save_path (str | None)**: 输出 .md 文件的保存路径。**没有默认值，调用时必须显式传入**；
      传 None 时走兜底命名 `./pdf转化后的md文件（<时间戳>）.md`
      （注意：传 None 会先触发一次 `open(None)` 的 TypeError，被捕获并记入 errors.log，
      之后才执行兜底写入，日志里会多一条无害记录）。
    - **source_path (str, optional)**: 源文件路径，可为 MarkItDown 支持的任意格式。
      Defaults to SOURCE_PATH（仅为占位默认值，实际调用请显式传入）。
    - **mode (str, optional)***: 文件写入模式，同内置 open() 的 mode，默认 "w" 覆盖写入。
      Defaults to "w".
    - **encoding (str | None, optional)**: 文件写入编码。Defaults to "utf-8".

    ***Returns***:
    - **dict[str, str | Any]**: 始终返回字典，键含：
      1. "text"（转换得到的 Markdown 文本）、
      2. "save_path"（**实际**落盘路径，触发兜底命名时会与入参不同）、
      3. "source_path"（源文件路径）。

    ***Raises***:
    - 写入阶段的异常不向外抛出：首次写入失败会记日志并用兜底文件名重试；
      若兜底写入再次失败，异常会被 `finally` 中的 `return` 吞掉，函数静默返回。
    - `markitdown.convert()` 位于 try 之外，其异常（如 FileNotFoundError、
      不支持的格式、缺失可选依赖）会正常抛给调用方。

    ***Example***:
    ```python
    info = transfer_file_into_markdown_format(
        save_path=None, source_path=r"D:\物料\舆情专报.pdf"
    )
    print(info["save_path"])   # 实际落盘路径，可能不是入参
    print(info["text"][:200])  # 正文前 200 字
    ```

    ***Note***:
    - 返回值里的 `save_path` 才是真实落盘路径，不要假定等于入参。
    - 兜底文件名与 `errors.log` 均落在**当前工作目录**，不是模块所在目录。
    - 每次调用都会新建一个 `MarkItDown()` 实例；批量转换时可复用实例提速。
    """
    markitdown: MarkItDown = MarkItDown()
    result: DocumentConverterResult = markitdown.convert(source=source_path)
    text: str = result.text_content
    try:
        with open(file=save_path, mode=mode, encoding=encoding) as file:
            file.write(text)
    except Exception as errors:
        save_time = datetime.datetime.now().strftime(r"%Y年%m月%d日 %H时%M分%S秒")
        save_path = f"./pdf转化后的md文件（{save_time}）.md"
        with open(file="./errors.log", mode="a", encoding="utf-8") as file:
            print(f"{errors}，{save_time }\n", file=file)
        with open(file=save_path, mode=mode, encoding=encoding) as file:
            file.write(text)
    else:
        save_time = datetime.datetime.now().strftime(r"%Y年%m月%d日 %H时%M分%S秒")
        print(f"{'已转化文档':*^120}\n保存地址：{save_path}\n保存时间{save_time}")
    finally:
        print(f"{'程序结束':*^120}")

    results: dict[str, str | Any] = {
        "text": text,
        "save_path": save_path,
        "source_path": source_path,
    }
    return results
