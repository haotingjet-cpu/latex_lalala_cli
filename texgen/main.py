from pathlib import Path
from .result import Result
from typing import Self
from dataclasses import dataclass

@Result.catch
def main() -> Result[None, str]:
    import sys
    arg = sys.argv
    if len(arg) < 2:
        return Result.Err(f"arg 數量不能小於 2\narg:{arg}")
    arg.pop(0)

    act = arg.pop(0)
    if act == "new":
        run_arg = RunArg(arg=arg).process().q().check_p_to_defalt().q()
        if run_arg.to_display:
            run_arg.display()
        if run_arg.need:
            project = TexProject(run_arg)
            project.create().q()
        
    else:
        print(f"[error] 沒有 {act} 的指令")
    return Result.Ok()

@dataclass
class ProjectData():
    name:     str = "project"
    compiler: str = "lualatex"
    author:  None | str = None
    date:    None | str = None
    title:   None | str = None
    bib:     bool = False
    minted:  bool = False
    image:   bool = True
    make_title: bool = True
    
    def display(self) -> None:
        from datetime import datetime
        tab = " " * 4
        
        print("project:")
        print(tab + f"name:       {self.name}")
        print(tab + f"date:       {self.date if self.date else datetime.now().date()}")
        print(tab + f"author:     {self.author if self.author else "unknown"}")
        print(tab + f"title:     {self.title if self.title else "unknown"}")
        print(tab + f"compilor:   {self.compiler}")
        print(tab + f"has .bib:   {self._bool_to_yes(self.bib)}")
        print(tab + f"has image:  {self._bool_to_yes(self.image)}")
        print(tab + f"use minted: {self._bool_to_yes(self.minted)}")
    
    @staticmethod
    def _bool_to_yes(b: bool) -> str:
        return "yes" if b else "no"
    
class RunArg():
    def __init__(self, arg: list[str]) -> None:
        self._arg = arg
        self.need = True
        self.has_athor_date = False
        self.has_title = False
        self.to_display = True
        self.data = ProjectData()
    
    def display(self):
        self.data.display()
    
    @Result.catch
    def process(self) -> Result[Self, str]:
        arg_len = len(self._arg)
        check = [True for i in range(arg_len)]
        
        # 小專案不引入 argparse
        i = 0
        while i < arg_len:
            if self._arg[i] == "-n" or self._arg[i] == "--name":
                if not (i + 1 < arg_len):
                    return Result.Err("name 沒賦值")
                else:
                    check[i] = False
                    check[i+1]=False
                    self.data.name = self._arg[i + 1]
                    i += 1
            elif self._arg[i] == "-h" or self._arg[i] == "--help":
                self.need = False
                self.to_display = False
                check[i] = False
                print(self.help_string())
            
            elif self._arg[i] == "-b" or self._arg[i] == "--bib":
                self.data.bib = True
                check[i] = False
            elif self._arg[i] == "-nm":
                self.data.make_title = False
                check[i] = False
            
            elif self._arg[i] == "-ni":
                self.data.image = False
                check[i] = False
            
            elif self._arg[i] == "-q":
                self.to_display = False
                check[i] = False
            
            elif self._arg[i] == "-c" or self._arg[i] == "--compiler":
                if not (i + 1 < arg_len):
                    return Result.Err("compiler 類型沒賦值")
                else:
                    check[i] = False
                    check[i+1]=False
                    self.data.compiler = self._arg[i + 1]
                    i += 1
            elif self._arg[i] == "-a" or self._arg[i] == "--author":
                if not (i + 1 < arg_len):
                    return Result.Err("author 名稱漏寫")
                else:
                    self.has_athor_date = True
                    check[i] = False
                    check[i+1]=False
                    self.data.author = self._arg[i + 1]
                    i += 1
            elif self._arg[i] == "-t" or self._arg[i] == "--title":
                if not (i + 1 < arg_len):
                    return Result.Err("title 名稱漏寫")
                else:
                    self.has_title = True
                    check[i] = False
                    check[i+1]=False
                    self.data.title = self._arg[i + 1]
                    i += 1
            elif self._arg[i] == "-d" or self._arg[i] == "--date":
                if not (i + 1 < arg_len):
                    return Result.Err("date 未提供")
                else:
                    self.has_athor_date = True
                    check[i] = False
                    check[i+1]=False
                    self.data.date = self._arg[i + 1]
                    i += 1
            elif self._arg[i] == "-m" or self._arg[i] == "--minted":
                
                @Result.safe(err_msg=True)
                def has_pygments() -> bool:
                    import shutil
                    import importlib.util
                    return bool(shutil.which("pygmentize")) and bool(importlib.util.find_spec("pygments"))
                check[i] = False
                if has_pygments().q():
                    self.data.minted = True
                else:
                    print("系統未安裝 minted 必備套件 `pygmentize`")
                    print("已省略添加 minted")
            i += 1
        
        if self.to_display:
            # 輸出未定義 arg
            y = False
            for b, arg in zip(check, self._arg):
                if y:
                    print(", ", end="")
                if b:
                    if not y:
                        print("unknown arg: [ ", end="")
                        y = True
                    print(f"{arg}", end="")
            if y:    
                print(" ]")
        
        return Result.Ok(self)

    @Result.catch
    def check_p_to_defalt(self) -> Result[Self, str]:
        if self.data.date == "today":
            self.data.date = r"\today"
        if self.data.make_title:
            if self.has_athor_date:
                if not self.has_title:
                    return Result.Err("指定時間或作者後必定要指定 title")
        return Result.Ok(self)
    
    def help_string(self) -> str:
        
        return """help:
    -q : 靜默執行
    -ni: 不生成 image 資料夾
    -nm: 不生成預設 title page
    -b, --bib:  建立 bib 檔案
    -n, --name: 指定資料夾名稱
    -h, --help: 取得指令說明
    -d, --date: 指定日期, 預設 `\\today`
    -t, --title :   指定專案標題
    -a, --author:   指定作者名稱
    -m, --minted:   使用 minted 套件
    -c, --compiler: 指定編譯器(尚未實作)"""

class TexProject():
    def __init__(self, arg: RunArg) -> None:
        self.data = arg.data
        self.path = Path.cwd() / Path(self.data.name)
    
    @Result.safe(err_msg=True)
    def _create_dir(self):
        self.path.mkdir(parents=True, exist_ok=True)
    
    @Result.safe(err_msg=True)
    def _create_image_dir(self):
        image = self.path / "image"
        image.mkdir(parents=True, exist_ok=True)
    
    @Result.safe(err_msg=True)
    def _create_tex(self):
        from . import  tex_word
        tex_path = self.path / "main.tex"
        
        s = tex_word.auto_include + tex_word.lua_cjk
        if self.data.bib:
            s += tex_word.bib
        if self.data.minted:
            s += tex_word.minted
        if self.data.author is not None:
            s += tex_word.author(self.data.author, self.data.make_title)
        if self.data.title is not None:
            s += tex_word.title(self.data.title, self.data.make_title)
        if self.data.date is not None:
            s += tex_word.date(self.data.date, self.data.make_title)

        with tex_path.open(mode="w", encoding="utf-8") as f:
            f.write(s.unpack())
    
    @Result.safe(err_msg=True)
    def _create_latexmkrc(self):
        from . import  tex_word
        latexmkrc = self.path / ".latexmkrc"
        with latexmkrc.open(mode="w", encoding="utf-8") as f:
            f.write(tex_word.latexmkrc(self.data.minted))
    
    @Result.safe(err_msg=True)
    def _create_bib(self):
        bib_path = self.path / "references.bib"
        bib_path.touch() 
    
    @Result.catch
    def create(self) -> Result[Self, str]:
        self._create_dir().q()
        if self.data.image:
            self._create_image_dir().q()
        self._create_tex().q()
        self._create_latexmkrc().q()
        if self.data.bib:
            self._create_bib().q()
        return Result.Ok(self)
    

def cli() -> None:
    main().match(
        ok=lambda _: None,
        err=lambda msg: print(f"專案建立失敗：{msg}"),
    )
    
if __name__ == "__main__":
    cli()
