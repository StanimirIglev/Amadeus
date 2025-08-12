STRING_SEARCH_INPUT_MR = """
    not <_inpFollowUp_>.<StringSearch_INPUT>.<text> = <_inpSource_>.<StringSearch_INPUT>.<text> and
    <_inpFollowUp_>.<StringSearch_INPUT>.<pattern> = <_inpSource_>.<StringSearch_INPUT>.<pattern> and
    str.indexof(<_inpFollowUp_>.<StringSearch_INPUT>.<text>, <_inpFollowUp_>.<StringSearch_INPUT>.<pattern>, 0) = str.indexof(<_inpSource_>.<StringSearch_INPUT>.<text>, <_inpSource_>.<StringSearch_INPUT>.<pattern>, 0) and
    str.len(<_inpFollowUp_>.<StringSearch_INPUT>.<text>) = str.len(<_inpSource_>.<StringSearch_INPUT>.<text>)
"""

STRING_SEARCH_OUTPUT_MR = """
    <_outFollowUp_>.<StringSearch_OUTPUT> = <_outSource_>.<StringSearch_OUTPUT>
"""
