from dataclasses import dataclass
from typing import Self

class istr():
    def __init__(self, word=None) -> None:
        self.word: str|None = word
    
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
interval = istr("\n"*2)
artical_set = istr(r"\documentclass[12pt]{article}")

start_word_o = r"\begin{document}"
end_word_o = r"\end{document}"
interval_o = "\n"*2
artical_set_o = r"\documentclass[12pt]{article}"


@dataclass
class Word():
    include_word: istr = istr()
    inner_front_word:istr = istr()
    inner_back_word: istr = istr()
    help_word: istr = istr()
    
    
    def __add__(self, other: Self) -> Self:
        new = self.__class__()
        new.include_word = self.include_word + other.include_word
        new.inner_front_word = self.inner_front_word + other.inner_front_word
        new.inner_back_word = self.inner_back_word + other.inner_back_word
        new.help_word = self.help_word + other.help_word
        return new
    
    def __iadd__(self, other: Self) -> Self:
        self.include_word +=  other.include_word
        self.inner_front_word += other.inner_front_word
        self.inner_back_word +=  other.inner_back_word
        self.help_word +=  other.help_word
        
        return self
    
    def pack(self) -> str:
        s = (artical_set + self.include_word 
             + start_word 
             + self.inner_front_word
             + interval
             + self.inner_back_word 
             + end_word 
             + self.help_word
             )
        return s.unpack()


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
\usepackage{pdfpages}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{hyperref}
\usepackage{zhnumber}
\usepackage{graphbox}
\usepackage{array}"""

def author(name: str):
    return fr"\author{{{name}}}"
def date(name: str | None):
    if name is None:
        name = r"\today"
    return fr"\date{{{name}}}"

lua_cjk = r"\usepackage{luatexja-fontspec}"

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