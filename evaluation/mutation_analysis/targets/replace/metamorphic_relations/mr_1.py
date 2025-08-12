REPLACE_INPUT_MR = """
    not <_inpFollowUp_>..<old> = <_inpSource_>..<old>
    and not str.contains(<_inpSource_>..<original>, <_inpFollowUp_>..<old>)
    and <_inpFollowUp_>..<original> = str.replace_all(<_inpSource_>..<original>, <_inpSource_>..<old>, <_inpFollowUp_>..<old>)
    and <_inpFollowUp_>..<new> = <_inpSource_>..<new>
"""

REPLACE_OUTPUT_MR = """
    <_outFollowUp_> = <_outSource_>
"""
