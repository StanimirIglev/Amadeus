import re

import pytest

from amadeus.generators.placeholder_resolver import (
    generate_random_by_regex,
    generate_random_number,
    generate_random_string,
    replace_placeholders,
)


@pytest.mark.parametrize(
    ("min_val", "max_val"),
    [
        (1, 10),
        (-10, -1),
        (-5, 5),
        (0, 0),
        (100, 100),
    ],
)
def test_generate_random_number(min_val: int, max_val: int) -> None:
    result = int(generate_random_number(min_val, max_val))
    assert min_val <= result <= max_val, f"Expected {min_val} <= {result} <= {max_val}"


@pytest.mark.parametrize(
    ("min_len", "max_len"),
    [
        (1, 5),
        (3, 3),
        (5, 10),
        (0, 0),
    ],
)
def test_generate_random_string(min_len: int, max_len: int) -> None:
    result = generate_random_string(min_len, max_len)
    assert min_len <= len(result) <= max_len, (
        f"Expected string length {min_len} <= {len(result)} <= {max_len}"
    )
    if result:
        assert result.isalpha(), "Generated string should only contain letters"


@pytest.mark.parametrize(
    "pattern",
    [
        r"\d{4}-\d{2}-\d{2}",
        r"[A-Z]{5}",
        r"[a-zA-Z]{3,7}",
        r"[0-9]{2,5}",
    ],
)
def test_generate_random_by_regex(pattern: str) -> None:
    result = generate_random_by_regex(pattern)
    assert re.fullmatch(pattern, result), (
        f"Generated string '{result}' does not match pattern '{pattern}'"
    )


@pytest.mark.parametrize(
    ("input_text", "expected_patterns"),
    [
        ("asdf#NUM(1,5)#zxc", [r"asdf[1-5]zxc"]),
        (
            "test#STR(1,3)#end",
            [r"test[a-zA-Z]{1,3}end"],
        ),
        (
            "val#REGEX(\d{4}-\d{2}-\d{2})#here",
            [r"val\d{4}-\d{2}-\d{2}here"],
        ),
        (
            "#NUM(-5,5)# and #NUM(10,20)#",
            [r"-?\d and \d\d"],
        ),
        (
            "#STR(1,2)# and #STR(3,5)#",
            [r"[a-zA-Z]{1,2} and [a-zA-Z]{3,5}"],
        ),
        (
            "Nothing to replace here",
            ["Nothing to replace here"],
        ),
    ],
)
def test_replace_placeholders(input_text: str, expected_patterns: list[str]) -> None:
    result = replace_placeholders(input_text)
    for pattern in expected_patterns:
        assert re.fullmatch(pattern, result), (
            f"'{result}' does not match expected pattern '{pattern}'"
        )


@pytest.mark.parametrize(
    "invalid_input",
    [
        "Wrong#NUM(5-10)#format",
        "#STR(10)#",
        "##",
        "#INVALIDTYPE(1,2)#",
    ],
)
def test_invalid_placeholders(invalid_input: str) -> None:
    result = replace_placeholders(invalid_input)
    assert result == invalid_input, (
        f"Unexpected modification of invalid input: {result}"
    )
