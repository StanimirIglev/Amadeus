import string

STRING_SEARCH_INPUT_GRAMMAR = {
    "<start>": ["<StringSearch_INPUT>"],
    "<StringSearch_INPUT>": ["<text> | <pattern>"],
    "<text>": ["<string>"],
    "<pattern>": ["<string>"],
    "<string>": ["<char><string>", "<char>"],
    "<char>": list(string.ascii_letters + string.digits),
}

STRING_SEARCH_INPUT_SEMANTICS = """
str.contains(<text>, <pattern>) and 
str.len(<text>) + str.len(<pattern>) > 10
"""

STRING_SEARCH_OUTPUT_GRAMMAR = {
    "<start>": ["<StringSearch_OUTPUT>"],
    "<StringSearch_OUTPUT>": ["-1", "<int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

STRING_SEARCH_OUTPUT_SEMANTICS = """true"""
