from ..result import Result
from ..test import Test
from .new import RunArg

def test_new():
    test = Test()
    test.add(minted_test, desc="[minted_test]")
    test.add(check_p_to_defalt_test, desc="[today_to_latex]")
    test.run_test()


@Result.catch
def minted_test() -> Result[None,str]:
    from unittest.mock import patch
    with patch("shutil.which", return_value=None):
        res = RunArg.has_pygments().unwrap()
        if not res == False:
            return Result.Err(f"res: {res}")
    return Result.Ok()

@Result.catch  
def check_p_to_defalt_test() -> Result[None,str]:
    arg = RunArg()
    arg.data.date = "today"
    arg = arg.check_p_to_defalt().q()
    
    if arg.data.date == r"\today":
        return Result.Ok()
    else:
        return Result.Err(f"date: {arg.data.date}")
    
    