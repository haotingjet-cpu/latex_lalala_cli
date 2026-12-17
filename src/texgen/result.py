from collections.abc import Callable
from functools import wraps
from typing import Any, Generic, Literal, ParamSpec, TypeVar, overload

T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")
T_ok = TypeVar("T_ok")
E_err = TypeVar("E_err")
P = ParamSpec("P")


class _EarlyReturn(Exception):
    """模仿 Rust 的 `?`"""

    def __init__(self, result: "Result[Any, Any]") -> None:
        self.result = result


class Result(Generic[T, E]):
    def __init__(self, ok: bool = True, value: Any = None) -> None:
        self._ok = ok
        self._value = value

    @overload
    @staticmethod
    def Ok() -> "Result[None, Any]": ...
    @overload
    @staticmethod
    def Ok(value: T_ok) -> "Result[T_ok, Any]": ...
    @staticmethod
    def Ok(value: Any = None) -> "Result[Any, Any]":
        return Result(ok=True, value=value)

    @overload
    @staticmethod
    def Err() -> "Result[Any, None]": ...
    @overload
    @staticmethod
    def Err(error: E_err) -> "Result[Any, E_err]": ...
    @staticmethod
    def Err(error: Any = None) -> "Result[Any, Any]":
        return Result(ok=False, value=error)

    @property
    def is_ok(self) -> bool:
        return self._ok

    @property
    def is_err(self) -> bool:
        return not self._ok

    def unwrap(self) -> T:
        if self._ok:
            return self._value
        raise RuntimeError(f"[panic] {self._value}")

    def unwrap_or(self, default: U) -> T | U:
        return self._value if self._ok else default

    def match(self, ok: Callable[[T], U], err: Callable[[E], U]) -> U:
        if self._ok:
            return ok(self._value)
        return err(self._value)

    def map_err(self, op: Callable[[E], U]) -> "Result[T, U]":
        if self._ok:
            return Result.Ok(self._value)
        return Result.Err(op(self._value))

    def q(self) -> T:
        """外層函式必需一定要加上 @Result.catch"""
        if self._ok:
            return self._value
        raise _EarlyReturn(self)

    @staticmethod
    def catch(
        func: Callable[P, "Result[T_ok, E_err]"],
    ) -> Callable[P, "Result[T_ok, E_err]"]:
        """搭配 .q() 使用，這是裝飾器"""

        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> "Result[T_ok, E_err]":
            try:
                return func(*args, **kwargs)
            except _EarlyReturn as e:
                return e.result

        return wrapper

    @overload
    @staticmethod
    def safe(
        *exceptions: type[Exception],
        err_msg: Literal[True],
    ) -> Callable[[Callable[P, T_ok]], Callable[P, "Result[T_ok, str]"]]: ...

    @overload
    @staticmethod
    def safe(
        *exceptions: type[Exception],
        err_msg: Literal[False] = False,
    ) -> Callable[[Callable[P, T_ok]], Callable[P, "Result[T_ok, Exception]"]]: ...

    @staticmethod
    def safe(
        *exceptions: type[Exception],
        err_msg: bool = False,
    ) -> Callable[[Callable[P, T_ok]], Callable[P, "Result[T_ok, Any]"]]:
        """包裝用 `throw` 的函數使其回傳 Result"""
        target_excs = exceptions if exceptions else (Exception,)

        def decorator(func: Callable[P, T_ok]) -> Callable[P, "Result[T_ok, Any]"]:
            @wraps(func)
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> "Result[T_ok, Any]":
                try:
                    return Result.Ok(func(*args, **kwargs))
                except _EarlyReturn:
                    # 確保內部若混用 .q() 時，不會被 safe 誤攔截
                    raise
                except target_excs as e:
                    return Result.Err(str(e) if err_msg else e)

            return wrapper

        return decorator

    def __repr__(self) -> str:
        state = "Ok" if self._ok else "Err"
        return f"Result.{state}({self._value!r})"
