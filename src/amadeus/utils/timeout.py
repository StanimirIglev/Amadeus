import signal
import types
from collections.abc import Generator
from contextlib import contextmanager


@contextmanager
def timeout(
    seconds: int = 1,
    error_message: str = "Timeout",
) -> Generator[None, None, None]:
    """Context manager to raise a TimeoutError after a specified number of seconds.

    Args:
        seconds (int): The number of seconds before the timeout. Default is 1.
        error_message (str): The error message to be used in the TimeoutError.
            Default is "Timeout".

    Raises:
        TimeoutError: When the specified timeout is reached.
    """

    def handle_timeout(_: int, __: types.FrameType | None) -> None:
        raise TimeoutError(error_message)

    original_handler = signal.signal(signal.SIGALRM, handle_timeout)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, original_handler)
