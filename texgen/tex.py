from dataclasses import dataclass
from typing import Self, overload

class istr():
    def __init__(self, word=None) -> None:
        self.word: str|None = word
    
    @classmethod
    def use_package(cls, package: str, setting:str | None = None ) -> Self:
        setting = "[" + setting+ "]" if setting else ""
        return cls(fr"\usepackage{setting}{{{package}}}")
    
    @classmethod
    def author(cls, name: str) -> Self:
        return cls(fr"\author{{{name}}}")
    
    @classmethod
    def date(cls, date: str | None) -> Self:
        if date is None:
            date = r"\today"
        return cls(fr"\date{{{date}}}")
    
    @classmethod
    def title(cls, text: str) -> Self:
        return cls(rf"\title{{{text}}}")
        
    def __add__(self, other: Self) -> Self:
        if self.word is not None:
            if other.word is not None:
                return self.__class__((self.word or "") + "\n" + (other.word or "")) # 反正 None 一定不是
            else:
                return self
        else:
            return other # 不管 other 是不是 None 反正一定是跟 other 一樣
    
    def unpack(self) -> str:
        return (self.word or "")

start_word = istr(r"\begin{document}")
end_word = istr(r"\end{document}")
interval = istr("")
artical_set = istr(r"\documentclass[12pt]{article}")



@dataclass
class Word():
    include_word: istr = istr()
    outer_front: istr = istr()
    inner_front_word:istr = istr()
    inner_back_word: istr = istr()
    help_word: istr = istr()
    maketitle: bool = False
    
    @classmethod
    def use_package(cls, package: list[str | tuple[str, str | None]]) -> Self:
        include = istr()
        for opt in package:
            if isinstance(opt, str):
                include += istr.use_package(opt)
            else:
                include += istr.use_package(opt[0], opt[1])
        return cls(include_word=include)

    @classmethod
    def date(cls, date: str | None = None) -> Self:
        return  cls(outer_front = istr.date(date), maketitle = True)
    
    @classmethod
    def author(cls, name: str) -> Self:
        return cls(outer_front=istr.author(name), maketitle = True)
    
    @classmethod
    def title(cls, text: str) -> Self:
        return cls(outer_front=istr.title(text), maketitle=True)

    
    def __add__(self, other: Self) -> Self:
        new =  self.__class__(
        maketitle = self.maketitle or other.maketitle,
        include_word = self.include_word + other.include_word,
        outer_front = self.outer_front + other.outer_front,
        inner_front_word = self.inner_front_word + other.inner_front_word,
        inner_back_word = self.inner_back_word + other.inner_back_word,
        help_word = self.help_word + other.help_word,
        )
        return new
    
    def __iadd__(self, other: Self) -> Self:
        self.maketitle = self.maketitle or other.maketitle
        self.include_word +=  other.include_word
        self.outer_front += other.outer_front
        self.inner_front_word += other.inner_front_word
        self.inner_back_word +=  other.inner_back_word
        self.help_word +=  other.help_word
        
        return self
    
    def pack(self) -> str:
        s = (artical_set 
             + self.include_word
             + self.outer_front
             + start_word 
             + self.inner_front_word
             + (istr(r"\maketitle") if self.maketitle else istr())
             + interval
             + self.inner_back_word 
             + end_word 
             + self.help_word
             )
        return s.unpack()

date = Word.date
author = Word.author
title = Word.title

auto_include = Word.use_package([
    ("geometry", "a4paper,margin=2cm"),
    "setspace",
    "indentfirst",
    "graphicx",
    "amsmath",
    "amssymb",
    "booktabs",
    "threeparttable",
    "subcaption",
    "float",
    "enumitem",
    "hyperref",
    "zhnumber",
    "graphbox",
    "array"
    ])
lua_cjk = (Word.use_package(["luatexja-fontspec"]))
minted = (Word.use_package(["minted"]))
bib_include = ( Word.use_package([("biblatex", "backend=biber, style=apa")]) 
               + Word(
                   outer_front=istr(r"\addbibresource{references.bib}"),
                   inner_back_word=istr(r"\printbibliography[title={references}]"),
                   help_word=istr("% [BibLaTeX 提示] 引用請用 \\parencite{key} 或 \\textcite{key}"),
                   ))

start_word_o = r"\begin{document}"
end_word_o = r"\end{document}"
interval_o = "\n"*2
artical_set_o = r"\documentclass[12pt]{article}"

include_word = r"""\documentclass[12pt]{article}
\usepackage[a4paper,margin=2cm]{geometry}
\usepackage{setspace}
\usepackage{indentfirst}
\usepackage{graphicx}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{booktabs}
\usepackage{threeparttable}
\usepackage{subcaption}
\usepackage{float}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{hyperref}
\usepackage{zhnumber}
\usepackage{graphbox}
\usepackage{array}"""

lua_cjk_o = r"\usepackage{luatexja-fontspec}"

bib_include = r"""\usepackage[backend=biber, style=apa]{biblatex} 
\addbibresource{references.bib}"""

bib_print = r"\printbibliography[title={references}]"




minted = r"\usepackage{minted}"
def latexmkrc(minted: bool):
    s = f"-shell-escape" if minted else ""
    return fr"""#
$pdf_mode = 4;

$lualatex = 'lualatex {s} -file-line-error -halt-on-error -interaction=nonstopmode -synctex=1 %O %S';

$bibtex_use = 2;

$out_dir = 'build';

$clean_ext = 'synctex.gz synctex.gz(busy) run.xml tex.bak bbl bcf fdb_latexmk fls nav snm vrb';
"""