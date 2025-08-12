DAY_OF_WEEK_INPUT_GRAMMAR = {
    "<start>": ["<DOW_INPUT>"],
    "<DOW_INPUT>": ["<day> <month> <year>"],
    "<day>": ["<digit><digit>"],
    "<month>": ["<digit><digit>"],
    "<year>": ["<digit><digit><digit><digit>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

DAY_OF_WEEK_INPUT_SEMANTICS = """
str.to.int(<month>) > 0 and str.to.int(<month>) <= 12 and str.to.int(<year>) > 1583 and str.to.int(<day>) > 0
and (
    str.to.int(<month>) = 2 and (
        (
            (str.to.int(<year>) mod 4 = 0 and not str.to.int(<year>) mod 100 = 0) 
            or 
            (str.to.int(<year>) mod 400 = 0)
        ) and str.to.int(<day>) <= 29
        or 
        (str.to.int(<day>) > 0 and str.to.int(<day>) <= 28)
    )
    or
        (str.to.int(<month>) = 1 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31)
    or
        (str.to.int(<month>) = 3 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31)
    or
        (str.to.int(<month>) = 4 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 30)
    or
        (str.to.int(<month>) = 5 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31)
    or
        (str.to.int(<month>) = 6 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 30)
    or
        (str.to.int(<month>) = 7 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31)
    or
        (str.to.int(<month>) = 8 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31)
    or  
        (str.to.int(<month>) = 9 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 30)
    or
        (str.to.int(<month>) = 10 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31)
    or
        (str.to.int(<month>) = 11 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 30)
    or
        (str.to.int(<month>) = 12 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31)
    )
"""

DAY_OF_WEEK_INPUT_SEMANTICS = """
str.to.int(<month>) > 0 and str.to.int(<month>) <= 12 and str.to.int(<year>) > 1583 and str.to.int(<day>) > 0 and str.to.int(<day>) <= 31
"""

DAY_OF_WEEK_OUTPUT_GRAMMAR = {
    "<start>": ["<DOW_OUTPUT>"],
    "<DOW_OUTPUT>": ["<days>"],
    "<days>": [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ],
}

DAY_OF_WEEK_OUTPUT_SEMANTICS = """true"""
