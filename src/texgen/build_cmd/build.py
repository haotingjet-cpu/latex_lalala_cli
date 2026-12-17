import subprocess
import sys
from argparse import ArgumentParser, Namespace
from dataclasses import dataclass, field
from pathlib import Path
from subprocess import Popen
from typing import Self

from ..result import Result
from .cmd_listener import KeyListener, abort_on_key

YELLO = "\x1b[33m\x1b[1m"
END = "\x1b[0m"


def create_build_opt(parser: ArgumentParser):
    parser.add_argument(
        "--watch", "-pvc", action="store_true", help="開啟 pvc 監測模式", dest="watch"
    )
    parser.add_argument(
        "-p", "--path", type=str, default=".", help="指定母資料夾", dest="folder_path"
    )
    parser.set_defaults(func=build)


@Result.catch
def build(args: Namespace) -> Result[None, str]:
    builder = Builder().process(mode=BuildMode(), args=args).q()
    builder.build().q()
    return Result.Ok()


def create_clean_opt(parser: ArgumentParser):
    parser.add_argument(
        "-p", "--path", type=str, default=".", help="指定母資料夾", dest="folder_path"
    )
    parser.set_defaults(func=clean)


@Result.catch
def clean(args: Namespace) -> Result[None, str]:
    builder = Builder().process(mode=CleanMode(), args=args).q()
    builder.clean().q()
    return Result.Ok()


def get_parent_folder(root: Path) -> Result[Path, str]:
    matches = list(root.glob(".latexmkrc"))
    if matches:
        return Result.Ok(matches[0].parent)

    to_search = input("是否搜尋子資料夾? [y/n]")
    if to_search.strip() not in ["y", "Y", "yes", "YES"]:
        return Result.Err("用戶已拒絕對子目錄進行搜索")

    found = next(root.rglob(".latexmkrc"), None)

    if found:
        return Result.Ok(found.parent)

    return Result.Err(f"目錄 {root} 下沒有用來編譯的 .latexmkrc 檔案")


class CleanMode:
    pass


@dataclass
class BuildMode:
    watch: bool = False


@dataclass
class Builder:
    mode: CleanMode | BuildMode = field(default_factory=BuildMode)
    folder: Path = Path(".")

    def _run_latexmk(self, cmd: list[str], folder: Path) -> Result[None, str]:
        with abort_on_key("q") as abort_ctx:
            with subprocess.Popen(
                cmd,
                cwd=folder,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                errors="replace",
                start_new_session=(sys.platform != "win32"),
            ) as process:
                abort_ctx.register(process)
                assert process.stdout is not None
                FRONT_AND_CLEAN = "\r\033[K"
                print(YELLO + "╭ " + END + f"開始對 {folder} 處理")
                for raw_line in process.stdout:
                    raw_line = raw_line.strip()
                    if raw_line == "-" * len(raw_line) and len(raw_line) > 0:
                        line = YELLO + "├─" + "─" * len(raw_line) * 3 + END
                    elif "Warning" in raw_line:
                        line = YELLO + "│ " + raw_line + END
                    else:
                        line = YELLO + "│ " + END + raw_line
                    sys.stdout.write(
                        f"{FRONT_AND_CLEAN}{line}\n{YELLO + '╰▶ ' + END + KeyListener.help_word()}"
                    )
                    sys.stdout.flush()
                print()

            if process.returncode != 0 and not abort_ctx.aborted:
                return self._not_exit_zero(process)

        return Result.Ok()

    @Result.catch
    def process(
        self, mode: CleanMode | BuildMode, args: Namespace
    ) -> Result[Self, str]:
        if isinstance(args.folder_path, str) and args.folder_path != ".":
            self.folder = Path(args.folder_path)

        self.mode = mode
        match self.mode:
            case BuildMode():
                self.mode.watch = args.watch
                return Result.Ok(self)
            case CleanMode():
                return Result.Ok(self)

    @Result.catch
    def clean(self) -> Result[None, str]:
        folder = get_parent_folder(self.folder).q()
        self._run_latexmk(["latexmk", "-c"], folder).q()
        return Result.Ok()

    @Result.catch
    def build(self) -> Result[None, str]:
        assert isinstance(self.mode, BuildMode)
        folder = get_parent_folder(self.folder).q()
        cmd = ["latexmk"] + (["-pvc"] if self.mode.watch else [])
        print(*cmd)
        self._run_latexmk(cmd, folder).q()
        return Result.Ok()

    @Result.safe(err_msg=True)
    @staticmethod
    def _not_exit_zero(process: Popen[str]) -> None:
        def _in():
            raise subprocess.CalledProcessError(process.returncode, process.args)

        _in()
