from typing import Callable
from amadeus.runners import FunctionRunner, Runner


def get_runner(target_func: Callable[[int, int], int]) -> Runner:
    """Create a runner for the heapsort function.

    Args:
        target_func (Callable[[int, int], int]): The heapsort implementation.

    Returns:
        Runner: The runner for the heapsort function.
    """
    return FunctionRunner(
        target=target_func,
        input_processor=lambda x: [eval(x)],
        output_processor=str,
    )
