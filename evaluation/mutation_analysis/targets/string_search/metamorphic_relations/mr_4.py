STRING_SEARCH_INPUT_MR = """
    <_inpFollowUp_>.<StringSearch_INPUT>.<text> = str.replace_all(<_inpSource_>.<StringSearch_INPUT>.<text>, <_inpSource_>.<StringSearch_INPUT>.<pattern>, <_inpFollowUp_>.<StringSearch_INPUT>.<pattern>) and
    not (= <_inpFollowUp_>.<StringSearch_INPUT>.<pattern> <_inpSource_>.<StringSearch_INPUT>.<pattern>)
"""

STRING_SEARCH_OUTPUT_MR = """
    <_outFollowUp_>.<StringSearch_OUTPUT> = <_outSource_>.<StringSearch_OUTPUT>
"""
