import subprocess
from pathlib import Path
from argparse import ArgumentParser, Namespace

def create_build_opt(parser: ArgumentParser):
    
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