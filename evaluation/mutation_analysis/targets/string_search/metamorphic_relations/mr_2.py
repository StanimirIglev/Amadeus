STRING_SEARCH_INPUT_MR = """
    <_inpFollowUp_>.<StringSearch_INPUT>.<pattern> = <_inpSource_>.<StringSearch_INPUT>.<pattern> and
    not str.contains(str.substr(<_inpFollowUp_>.<StringSearch_INPUT>.<text>, 0, 3), <_inpFollowUp_>.<StringSearch_INPUT>.<pattern>) and
    <_inpFollowUp_>.<StringSearch_INPUT>.<text> = str.substr(<_inpFollowUp_>.<StringSearch_INPUT>.<text>, 0, 3) str.++ <_inpSource_>.<StringSearch_INPUT>.<text>
"""

STRING_SEARCH_OUTPUT_MR = """
str.to.int(<_outFollowUp_>.<StringSearch_OUTPUT>) = str.to.int(<_outSource_>.<StringSearch_OUTPUT>) + 3
"""
