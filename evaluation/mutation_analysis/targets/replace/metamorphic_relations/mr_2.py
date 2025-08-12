REPLACE_INPUT_MR = """
    <_inpFollowUp_>..<old> = <_inpSource_>..<old>
    and <_inpFollowUp_>..<original> = <_inpSource_>..<original>
    and not <_inpFollowUp_>..<new> = <_inpSource_>..<new>
    and str.len(<_inpFollowUp_>..<new>) = str.len(<_inpSource_>..<new>)
    and not str.contains(<_inpSource_>..<original>, <_inpFollowUp_>..<new>)
"""

# abc a b -> bbc
# abc a e -> ebc
# -> len result is same
# -> there exist strings s_1 and s_2 of length s s.t. replace(source_orignal, s_1, s_2) = output_orginal

REPLACE_OUTPUT_MR = """
    str.len(<_outFollowUp_>..<result>) = str.len(<_outSource_>..<result>)
"""
