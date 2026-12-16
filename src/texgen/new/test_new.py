from argparse import Namespace
from unittest.mock import patch

from ..result import Result
from ..test import Test
from .new import RunArg


def test_new() -> Test:
    test = Test()
    test.add(minted_test, desc="[minted_test]")
    test.add(test_today_date_to_latex_today, desc="[today_date_to_latex_today]")
    test.add(test_check_author_without_title_fails, desc="[check_author_without_title]")
    test.add(
        test_author_without_title_but_no_make_title,
        desc="[author_without_title_but_no_make_title]",
    )
    return test


def make_args(**kwargs):
    defaults = {
        "name": None,
        "compiler": None,
        "author": None,
        "date": None,
        "title": None,
        "bib": False,
        "minted": False,
        "image": True,
        "make_title": True,
        "to_display": False,
    }
    defaults.update(kwargs)
    return Namespace(**defaults)


@Result.catch
def test_check_author_without_title_fails() -> Result[None, str]:
    args = make_args(author="Alice", make_title=True, title=None)
    res = RunArg().process(args).q().check_p_to_defalt()
    if res.is_err:
        return Result.Ok()
    else:
        return Result.Err(f"res.is_err : {res.is_err}")


@Result.catch
def test_author_without_title_but_no_make_title() -> Result[None, str]:
    args = make_args(author="Alice", make_title=False, title=None)
    res = RunArg().process(args).q().check_p_to_defalt()
    if res.is_ok:
        return Result.Ok()
    else:
        return Result.Err(f"res.is_err : {res.is_err}")


@Result.catch
def minted_test() -> Result[None, str]:
    with patch("shutil.which", return_value=None):
        res = RunArg.has_pygments().unwrap()
        if res != False:
            return Result.Err(f"res: {res}")
    return Result.Ok()


@Result.catch
def test_today_date_to_latex_today() -> Result[None, str]:
    arg = RunArg()
    arg.data.date = "today"
    arg = arg.check_p_to_defalt().q()

    if arg.data.date == r"\today":
        return Result.Ok()
    else:
        return Result.Err(f"date: {arg.data.date}")
