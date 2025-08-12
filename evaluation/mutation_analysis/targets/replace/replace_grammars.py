import string

REPLACE_INPUT_GRAMMAR = {
    "<start>": ["<Replace_INPUT>"],
    "<Replace_INPUT>": ["<original> <old> <new>"],
    "<original>": ["<text>"],
    "<old>": ["<text>"],
    "<new>": ["<text>"],
    "<text>": ["<char><text>", "<char>"],
    "<char>": list(string.ascii_lowercase),  # Using lowercase letters a-z
}

REPLACE_INPUT_SEMANTICS = """
str.contains(<original>, <old>)
and str.len(<old>) + str.len(<original>) > 10
and str.len(<old>) <= str.len(<original>)
"""


REPLACE_OUTPUT_GRAMMAR = {
    "<start>": ["<Replace_OUTPUT>"],
    "<Replace_OUTPUT>": ["<result>"],
    "<result>": ["<text>"],
    "<text>": ["<char><text>", "<char>"],
    "<char>": list(string.ascii_lowercase),  # Using lowercase letters a-z
}

REPLACE_OUTPUT_SEMANTICS = """true"""
