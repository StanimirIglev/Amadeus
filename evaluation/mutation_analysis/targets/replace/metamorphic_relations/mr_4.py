REPLACE_INPUT_MR = """
    <_inpFollowUp_>..<original> = (str.++ <_inpSource_>..<original> <_inpSource_>..<original>) and
    <_inpFollowUp_>..<old> = <_inpSource_>..<old> and
    <_inpFollowUp_>..<new> = <_inpSource_>..<new>
"""

# abc a b -> bbc
# abcabc a b -> bbcbbc

REPLACE_OUTPUT_MR = """
    <_outFollowUp_> = (str.++ <_outSource_> <_outSource_>)
"""
