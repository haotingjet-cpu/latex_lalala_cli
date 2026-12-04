import subprocess
from pathlib import Path
from argparse import ArgumentParser, Namespace
from dataclasses import dataclass
from ..result import Result
from typing import Self

def create_build_opt(parser: ArgumentParser):
    parser.add_argument("--watch", action="store_true", help="開啟 pvc 監測模式", dest="watch")
    parser.add_argument("--clean", action="store_true", help="清理快取檔案", dest="clean")
    parser.add_argument("-p", "--path", type=str, default=".", help="指定母資料夾", dest="folder_path")
    parser.set_defaults(func=build)

def build(args: Namespace):
    folder = Path(".")
    
    matches = list(folder.glob(".latexmkrc"))
    if not matches:
        if (input("是否搜尋子資料夾")) == "y":
            matches = come_on(folder=folder)
            if not matches:
                print("當前目錄下沒有可編譯 latex 專案")
                return
            first = matches[0]
            
    else:
        first = matches[0]
    print(f"在目錄 {first.parent} 發現可執行 latex 專案，即將開始編譯")
    build_runtime(first.parent)


def come_on(folder: Path) -> list[Path]:
    found = list(folder.rglob(".latexmkrc"))
    
    if found:
        return found
    else:
        return []
        
def build_runtime(parent: Path):
    with subprocess.Popen(
        ["latexmk"],
        cwd=parent,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        errors="replace"
    ) as process:
        assert process.stdout is not None

        for raw_line in process.stdout:
            line = raw_line.strip()
            print(line)

    if process.returncode != 0:
        raise subprocess.CalledProcessError(process.returncode, process.args)

class clean():
    pass
class watch():
    pass
class defalt_mode():
    pass

@dataclass
class builder():
    mode: clean | watch | defalt_mode = defalt_mode()
    folder: Path = Path(".")
    
    @Result.catch
    def process(self, args: Namespace)  -> Result[Self, str]:
        """將終端機接收的參數轉換成自己的內部值

        Args:
            args (Namespace): argparse 提供的輸入

        Returns:
            Result[Self, str]: 自己、錯誤信息
        """
        is_watch = args.watch
        is_clean = args.clean
        self.mode = self._switch_mode(is_watch, is_clean).q()
        if isinstance(args.folder_path, str) and not args.folder_path == "":
            self.folder = Path(args.folder_path) 
            
        return Result.Ok(self)
    
    @staticmethod
    def _switch_mode(is_watch: bool, is_clean: bool) -> Result[clean| watch| defalt_mode, str]:
        """Clean Code 原則，這個用來透過兩個 bool 值決定此次執行的模式

        Args:
            is_watch (bool): _description_
            is_clean (bool): _description_

        Returns:
            Result[clean| watch| defalt_mode, str]: _description_
        """
        if is_watch and is_clean:
            return Result.Err("清理和監測模式不能同時開啟")
        
        if (is_watch) and (not is_clean):
            return Result.Ok(watch())
        elif (is_clean) and (not is_watch):
            return Result.Ok(clean())
        else:
            return Result.Ok(defalt_mode())