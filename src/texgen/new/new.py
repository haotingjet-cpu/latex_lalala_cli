from argparse import ArgumentParser, Namespace
from dataclasses import dataclass
from pathlib import Path
from typing import Self, overload

from ..result import Result
from . import tex_word


@Result.safe(err_msg=True)
def create_new_option(sub_argparser: ArgumentParser):
    sub_argparser.add_argument(
        "-q", action="store_false", help="靜默執行", dest="to_display"
    )
    sub_argparser.add_argument(
        "-ni", action="store_false", help="不生成 image 資料夾", dest="image"
    )
    sub_argparser.add_argument(
        "-nm", action="store_false", help="不生成 title page", dest="make_title"
    )
    sub_argparser.add_argument(
        "-b", "--bib", action="store_true", help="是否引入 biblatex"
    )
    sub_argparser.add_argument(
        "-n", "--name", type=str, default=None, help="資料夾名稱"
    )
    sub_argparser.add_argument("-d", "--date", type=str, default=None, help="作品日期")
    sub_argparser.add_argument("-t", "--title", type=str, default=None, help="作品標題")
    sub_argparser.add_argument(
        "-a", "--author", type=str, default=None, help="作者名稱"
    )
    sub_argparser.add_argument(
        "-m", "--minted", action="store_true", help="使用 minted 套件"
    )
    sub_argparser.add_argument(
        "-c", "--compiler", type=str, default="lualatex", help="使用的編譯器"
    )

    sub_argparser.set_defaults(func=new_runtime)


@Result.catch
def new(args: Namespace) -> Result[None, str]:
    runarg = RunArg()
    runarg = runarg.process(args).q().check_p_to_defalt().q()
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


class RunArg:
    def __init__(self):
        self.need = True
        self.has_athor_date = False
        self.has_title = False
        self.to_display = True
        self.data = ProjectData()

    def display(self):
        self.data.display()

    @overload
    @staticmethod
    def _chose(a: str | None, b: str) -> str: ...

    @overload
    @staticmethod
    def _chose(a: str | None, b: str | None) -> str | None: ...

    @staticmethod
    def _chose(a: str | None, b: str | None) -> str | None:
        return a if bool(a) else b

    def process(self, args: Namespace) -> Result[Self, str]:
        """將 args 轉成私有變數"""
        self.data.name = self._chose(args.name, self.data.name)
        self.data.compiler = self._chose(args.compiler, self.data.compiler)
        self.data.author = self._chose(args.author, self.data.author)
        self.data.title = self._chose(args.title, self.data.title)
        self.data.date = self._chose(args.date, self.data.date)
        self.data.bib = args.bib
        self.data.minted = args.minted
        self.data.image = args.image
        self.data.make_title = args.make_title

        self.to_display = args.to_display
        self.has_title = bool(self.data.title)
        self.has_athor_date = bool(self.data.author) or bool(self.data.date)
        self.need = True
        return Result.Ok(self)

    @staticmethod
    @Result.safe(err_msg=True)
    def has_pygments() -> bool:
        import importlib.util
        import shutil

        return bool(shutil.which("pygmentize")) and bool(
            importlib.util.find_spec("pygments")
        )

    @Result.catch
    def check_p_to_defalt(self) -> Result[Self, str]:
        if self.data.date == "today":
            self.data.date = r"\today"
        if self.data.make_title and self.has_athor_date and not self.has_title:
            return Result.Err("指定時間或作者後必定要指定 title")
        if self.data.minted and not self.has_pygments().q():
            self.data.minted = False
            print("指定要添加 minted 套件但系統並沒有安裝 pygmentize")
            print("繼續輸出但不添加 minted")
        has_compiler = False
        for compiler, mode, _ in tex_word.compiler_list:
            if self.data.compiler == compiler:
                has_compiler = True
                self.data.mode = mode
        if not has_compiler:
            return Result.Err(f"不存在指定的編譯器 {self.data.compiler}")
        return Result.Ok(self)


@dataclass
class ProjectData:
    name: str = "project"
    compiler: str = "lualatex"
    mode: int = -1
    author: None | str = None
    date: None | str = None
    title: None | str = None
    bib: bool = False
    minted: bool = False
    image: bool = True
    make_title: bool = True

    def display(self) -> None:
        from datetime import datetime

        CYAN = "\033[96m"
        GREEN = "\033[92m"
        YELLOW = "\033[93m"
        GRAY = "\033[90m"
        BOLD = "\033[1m"
        RESET = "\033[0m"

        def fmt_bool(b: bool) -> str:
            return f"{GREEN}✔ yes{RESET}" if b else f"{GRAY}✘ no{RESET}"

        def fmt_unknown(val: str | None) -> str:
            return val if val else f"{GRAY}unknown{RESET}"

        items = [
            ("Name", f"{BOLD}{YELLOW}{self.name}{RESET}"),
            ("Title", fmt_unknown(self.title)),
            ("Author", fmt_unknown(self.author)),
            ("Date", self.date if self.date else str(datetime.now().date())),
            ("Compiler", self.compiler),
            ("Has .bib", fmt_bool(self.bib)),
            ("Has image", fmt_bool(self.image)),
            ("Use minted", fmt_bool(self.minted)),
        ]

        print(f"\n{BOLD}{CYAN}╭─ Project Configuration ─────────────────╮{RESET}")
        for key, val in items:
            print(f"{CYAN}│{RESET} {BOLD}{key:<11}{RESET} : {val}")
        print(f"{BOLD}{CYAN}╰─────────────────────────────────────────╯{RESET}\n")

    @staticmethod
    def _bool_to_yes(b: bool) -> str:
        return "yes" if b else "no"


class TexProject:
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

        s = tex_word.auto_include + tex_word.get_chinese_package_from_mode(
            self.data.mode
        )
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
        latexmkrc = self.path / ".latexmkrc"
        with latexmkrc.open(mode="w", encoding="utf-8") as f:
            f.write(
                tex_word.latexmkrc(self.data.minted, self.data.compiler, self.data.mode)
            )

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
