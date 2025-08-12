from typing import Any, Callable
from amadeus.runners import FunctionRunner, Runner


def get_runner(target_func: Callable[[int, int], int]) -> Runner[Any]:
    """Create a runner for the string search function.

    Args:
        target_func (Callable[[int, int], int]): The string search implementation.

    Returns:
        Runner: The runner for the string search function.
    """
    return FunctionRunner(
        target=target_func,
        input_processor=lambda x: x.split(" | "),
        output_processor=lambda x: str(x),
    )
