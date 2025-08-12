REPLACE_INPUT_MR = """
    <_inpFollowUp_>..<original> = str.replace_all(<_inpSource_>..<original>, <_inpSource_>..<old>, <_inpSource_>..<new>) and
    <_inpFollowUp_>..<old> = <_inpSource_>..<new> and
    <_inpFollowUp_>..<new> = <_inpSource_>..<new>
"""

# abc a b -> bbc
# bbc b b -> bbc

REPLACE_OUTPUT_MR = """
    <_outFollowUp_> = <_outSource_>
"""
