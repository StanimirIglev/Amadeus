ARRAY_GRAMMAR = {
    "<array>": ["[<integer-list>]"],
    "<integer-list>": ["<integer>", "<integer>, <integer-list>"],
    "<integer>": ["<digits>"],
    "<digits>": ["<digit>", "<non-zero-digit><digits>"],
    "<non-zero-digit>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

HEAP_SORT_INPUT_GRAMMAR = {
    "<start>": ["<HeapSort_INPUT>"],
    "<HeapSort_INPUT>": ["<array>"],
}
HEAP_SORT_INPUT_GRAMMAR.update(ARRAY_GRAMMAR)

HEAP_SORT_INPUT_SEMANTICS = """true"""

HEAP_SORT_OUTPUT_GRAMMAR = {
    "<start>": ["<HeapSort_OUTPUT>"],
    "<HeapSort_OUTPUT>": ["<array>"],
}
HEAP_SORT_OUTPUT_GRAMMAR.update(ARRAY_GRAMMAR)

HEAP_SORT_OUTPUT_SEMANTICS = """true"""
