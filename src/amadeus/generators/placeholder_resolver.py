import random
import re
import string

import exrex


def generate_random_number(min_val: int, max_val: int) -> str:
    """Generate a random integer within the given range."""
    return str(random.randint(min_val, max_val))


def generate_random_string(min_len: int, max_len: int) -> str:
    """Generate a random string of length between min_len and max_len."""
    length = random.randint(min_len, max_len)
    return "".join(random.choices(string.ascii_letters, k=length))


def generate_random_by_regex(pattern: str) -> str:
    """Generate a random string matching the given regex pattern."""
    return str(exrex.getone(pattern))


def replace_placeholders(text: str) -> str:
    """Find and replace placeholders in the input text with random values."""

    def replacement_function(match: re.Match[str]) -> str:
        """Process each matched placeholder and replaces it appropriately."""
        placeholder = match.group(1)

        # Match NUM(min, max)
        num_match = re.fullmatch(r"NUM\((-?\d+),\s*(-?\d+)\)", placeholder)
        if num_match:
            min_val, max_val = map(int, num_match.groups())
            return generate_random_number(min_val, max_val)

        # Match STR(min_len, max_len)
        str_match = re.fullmatch(r"STR\((\d+),\s*(\d+)\)", placeholder)
        if str_match:
            min_len, max_len = map(int, str_match.groups())
            return generate_random_string(min_len, max_len)

        # Match REGEX(pattern)
        regex_match = re.fullmatch(r"REGEX\((.+)\)", placeholder)
        # TODO: What if an invalid regex pattern is provided?
        if regex_match:
            pattern = regex_match.group(1)
            return generate_random_by_regex(pattern)

        return match.group(0)

    return re.sub(r"#(.*?)#", replacement_function, text)


# Example usage:
if __name__ == "__main__":
    input_text = r"""
    Random number: #NUM(-5,5)#,
    Random string: #STR(1, 3)#,
    Random value from regex: #REGEX(\d\d\d\d-\d\d-\d\d)#.
    End."""
    replaced_text = replace_placeholders(input_text)
    print("Original:", input_text)
    print("Replaced:", replaced_text)
