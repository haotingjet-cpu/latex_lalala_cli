import subprocess
from subprocess import Popen
from pathlib import Path
from argparse import ArgumentParser, Namespace
from dataclasses import dataclass, field
from ..result import Result
from typing import Self

def create_build_opt(parser: ArgumentParser):
    parser.add_argument("--watch", action="store_true", help="開啟 pvc 監測模式", dest="watch")
    parser.add_argument("-p", "--path", type=str, default=".", help="指定母資料夾", dest="folder_path")
    parser.set_defaults(func=build)

@Result.catch
def build(args: Namespace)  -> Result[None, str] :
    builder = Builder().process(mode=build_mode(),args=args).q()
    print(builder)
    builder.build()
    return Result.Ok()

def create_clean_opt(parser: ArgumentParser):
    parser.add_argument("-p", "--path", type=str, default=".", help="指定母資料夾", dest="folder_path")
    parser.set_defaults(func=clean)

@Result.catch
def clean(args: Namespace) -> Result[None, str]:
    builder = Builder().process(mode=clean_mode(),args=args).q()
    print(builder)
    builder.clean()
    return Result.Ok()

def get_parent_folder(root: Path) -> Result[Path, str]:
    matches = list(root.glob(".latexmkrc"))
    if matches:
        return Result.Ok(matches[0].parent)
    
    to_search = input("是否搜尋子資料夾? [y/n]")
    if to_search.strip() not in ['y', 'Y', 'yes', "yes"]:
        return Result.Err("用戶已拒絕對子目錄進行搜索")
    
    found = next(root.rglob(".latexmkrc"), None)
    
    if found:
        return Result.Ok(found.parent)
    
    return Result.Err(f"目錄 {root} 下沒有用來編譯的 .latexmkrc 檔案")

class clean_mode():
    pass

@dataclass
class build_mode():
    watch: bool = False
    
@dataclass
class Builder():
    mode: clean_mode | build_mode  = field(default_factory=build_mode)
    folder: Path = Path(".")
    
    @Result.catch
    def process(self, mode: clean_mode | build_mode ,args: Namespace)  -> Result[Self, str]:
        if isinstance(args.folder_path, str) and not args.folder_path == ".":
            self.folder = Path(args.folder_path) 
            
        self.mode = mode
        match self.mode:
            case build_mode():
                self.mode.watch = args.watch
                return Result.Ok(self)
            case clean_mode():
                return Result.Ok(self)
            
    @Result.catch
    def clean(self) -> Result[None, str]:
        cmd = ["latexmk", "-c"]
        
        folder = get_parent_folder(self.folder).q()
        with subprocess.Popen(
            cmd,
            cwd=folder,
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
            self._not_exit_zero(process).q() # 必然 Err
        
        return Result.Ok()
    
    @Result.catch
    def build(self) -> Result[None, str]:
        assert isinstance(self.mode, build_mode)
        
        folder = get_parent_folder(self.folder).q()
        cmd = ["latexmk"] + (["-pvc"] if self.mode.watch else [])
        print(*cmd)
        with subprocess.Popen(
            cmd,
            cwd=folder,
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
            self._not_exit_zero(process).q()
        return Result.Ok()
    
    @Result.safe(err_msg=True)
    @staticmethod
    def _not_exit_zero(process: Popen[str]):
        def _in():
            raise subprocess.CalledProcessError(process.returncode, process.args)
        _in()