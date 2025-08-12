TRIANGLE_INPUT_GRAMMAR = {
    "<start>": ["<Triangle_INPUT>"],
    "<Triangle_INPUT>": ["<a> <b> <c>"],
    "<a>": ["<int>"],
    "<b>": ["<int>"],
    "<c>": ["<int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

TRIANGLE_INPUT_SEMANTICS = """
    str.to.int(<Triangle_INPUT>.<a>) > 0 and str.to.int(<Triangle_INPUT>.<b>) > 0 and str.to.int(<Triangle_INPUT>.<c>) > 0
    and str.to.int(<Triangle_INPUT>.<a>) + str.to.int(<Triangle_INPUT>.<b>) > str.to.int(<Triangle_INPUT>.<c>)
    and str.to.int(<Triangle_INPUT>.<a>) + str.to.int(<Triangle_INPUT>.<c>) > str.to.int(<Triangle_INPUT>.<b>)
    and str.to.int(<Triangle_INPUT>.<b>) + str.to.int(<Triangle_INPUT>.<c>) > str.to.int(<Triangle_INPUT>.<a>) 
"""

TRIANGLE_OUTPUT_GRAMMAR = {
    "<start>": ["<Triangle_OUTPUT>"],
    "<Triangle_OUTPUT>": ["<type> <area> <perimeter>"],
    "<type>": ["Equilateral", "Isosceles", "Scalene"],
    "<area>": ["<float>"],
    "<float>": ["<int>.<int>"],
    "<perimeter>": ["<int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

TRIANGLE_OUTPUT_SEMANTICS = """true"""
