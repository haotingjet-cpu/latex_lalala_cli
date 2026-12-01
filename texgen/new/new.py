from dataclasses import dataclass
from ..result import Result
from pathlib import Path
from typing import Self, overload
from argparse import Namespace

@Result.catch
def new(args: Namespace) -> Result[None, str]:
    runarg = RunArg(arg=args)
    runarg = runarg.process().q().check_p_to_defalt().q()
    if runarg.to_display:
        runarg.display()
    if runarg.need:
        project = TexProject(runarg)
        project.create().q()
    
    return Result.Ok()

def new_runtime(args: Namespace):
        new(args).match(
        ok=lambda _: None,
        err=lambda msg: print(f"專案建立失敗：{msg}"),
    )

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
        
        from . import tex_word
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

class RunArg():
    def __init__(self, arg: Namespace) -> None:
        self._arg = arg
        self.need = True
        self.has_athor_date = False
        self.has_title = False
        self.to_display = True
        self.data = ProjectData()
    
    def display(self):
        self.data.display()
    
    @overload
    @staticmethod
    def _chose(a: str|None, b: str) -> str:...
    
    @overload
    @staticmethod
    def _chose(a: str|None, b: str|None) -> str|None:...
    
    @staticmethod
    def _chose(a: str|None, b: str| None) -> str|None:
        return a if bool(a) else b
    
    def process(self) -> Result[Self, str]:
        """將 args 轉成私有變數"""
        args = self._arg
        self.data.name = self._chose(args.name,self.data.name)
        self.data.compiler = self._chose(args.compiler,self.data.compiler)
        self.data.author = self._chose(args.author,self.data.author)
        self.data.title = self._chose(args.title,self.data.title)
        self.data.bib = args.bib
        self.data.minted = args.minted
        self.data.image = args.image
        self.make_title = args.make_title
        
        self.to_display = args.to_display
        self.has_title = bool(self.data.title)
        self.has_athor_date = bool(self.data.author) and bool(self.data.date)
        self.need = True
        return Result.Ok(self)

    @Result.catch
    def check_p_to_defalt(self) -> Result[Self, str]:
        if self.data.date == "today":
            self.data.date = r"\today"
        if self.data.make_title:
            if self.has_athor_date:
                if not self.has_title:
                    return Result.Err("指定時間或作者後必定要指定 title")
        if self.data.minted:
            @Result.safe(err_msg=True)
            def has_pygments() -> bool:
                import shutil
                import importlib.util
                return bool(shutil.which("pygmentize")) and bool(importlib.util.find_spec("pygments"))
            
            if not has_pygments().q():
                self.data.minted = False
                print("指定要添加 minted 套件但系統並沒有安裝 pygmentize")
                print("繼續輸出但不添加 minted")
        return Result.Ok(self)