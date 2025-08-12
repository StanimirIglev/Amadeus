from typing import Callable
from amadeus.runners import FunctionRunner, Runner


def get_runner(target_func: Callable[[int, int], int]) -> Runner:
    """Create a runner for the triangle program.

    Args:
        target_func (Callable[[int, int], int]): The triangle program.

    Returns:
        Runner: The runner for the triangle program.
    """
    return FunctionRunner(
        target=target_func,
        input_processor=lambda x: map(int, x.split()),
        output_processor=lambda x: " ".join(map(str, x)),
    )
