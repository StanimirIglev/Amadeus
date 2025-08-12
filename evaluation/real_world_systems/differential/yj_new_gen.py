import json
import random
from typing import Any

from faker import Faker

from amadeus.typedefs import ImmutableList

# Sample code for generating random JSON objects

fake = Faker()


def generate_random_value() -> Any:
    """Return a random value of varying types using Faker."""
    value_type = random.choice(["string", "int", "bool"])

    match value_type:
        case "string":
            return fake.word()
        case "int":
            return random.randint(0, 1000)
        case "bool":
            return fake.boolean()
        case _:
            return None


def generate_random_json_object(
    min_keys: int = 1,
    max_keys: int = 5,
) -> dict[str, Any]:
    """Generate a JSON object with random keys and values."""
    obj = {}
    num_keys = random.randint(min_keys, max_keys)

    for _ in range(num_keys):
        key = fake.unique.word()
        value = generate_random_value()
        obj[key] = value

    return obj


def generate_yj_input(min_keys: int = 1, max_keys: int = 5) -> str:
    """Generate a YJ input with random JSON objects."""
    return json.dumps(generate_random_json_object(min_keys, max_keys))


# ======================================================================

from amadeus.generators import TestCaseGenerator
from amadeus.generators.generator_backend import GeneratorBackend


class MyBackendGenerator(GeneratorBackend):
    """A custom backend generator for YJ input generation."""

    def generate(self) -> str:
        """Generate a YJ input string."""
        return generate_yj_input()


class MyTestCaseGenerator(TestCaseGenerator):
    """Custom TestCaseGenerator for YJ input generation."""

    def generate_test_case(self) -> ImmutableList[str]:
        return (self.generate_input(),)


if __name__ == "__main__":
    from yj import builder

    my_builder = builder.set_test_case_generator(
        MyTestCaseGenerator(MyBackendGenerator()),
    )
    test_bot = my_builder.build()
    test_bot.run(iterations=10)
