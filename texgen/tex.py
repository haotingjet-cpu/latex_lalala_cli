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

start_word = r"\begin{document}"
end_word = r"\end{document}"
interval = "\n"*2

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