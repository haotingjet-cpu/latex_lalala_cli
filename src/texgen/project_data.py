from dataclasses import dataclass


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
