# TODO: Should we stick to the fixed string "suf" or make it configurable?
STRING_SEARCH_INPUT_MR = """
    <_inpFollowUp_>.<StringSearch_INPUT>.<text> = <_inpSource_>.<StringSearch_INPUT>.<text> str.++ "suf" and
    <_inpFollowUp_>.<StringSearch_INPUT>.<pattern> = <_inpSource_>.<StringSearch_INPUT>.<pattern> and
    not str.contains("suf", <_inpFollowUp_>.<StringSearch_INPUT>.<pattern>)
"""

STRING_SEARCH_OUTPUT_MR = """
    <_outFollowUp_>.<StringSearch_OUTPUT> = <_outSource_>.<StringSearch_OUTPUT>
"""
