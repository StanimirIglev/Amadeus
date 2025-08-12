GCD_INPUT_GRAMMAR = {
    "<start>": ["<GCD_INPUT>"],
    "<GCD_INPUT>": ["<int> <int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

GCD_INPUT_SEMANTICS = """true"""


GCD_OUTPUT_GRAMMAR = {
    "<start>": ["<GCD_OUTPUT>"],
    "<GCD_OUTPUT>": ["<int>", "<error>"],
    "<error>": ["-1"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

GCD_OUTPUT_SEMANTICS = """true"""
