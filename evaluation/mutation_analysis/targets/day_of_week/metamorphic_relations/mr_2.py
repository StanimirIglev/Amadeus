# Metamorphic Relation #2: Week rollover
# If the input date is shifted by 7 days, the day of the week remains the same.

# Input metamorphic relation - 7-day shift
DAY_OF_WEEK_INPUT_MR = """
<_inpFollowUp_>.<DOW_INPUT>.<month> = <_inpSource_>.<DOW_INPUT>.<month>
and <_inpFollowUp_>.<DOW_INPUT>.<year> = <_inpSource_>.<DOW_INPUT>.<year>
and str.to.int(<_inpFollowUp_>.<DOW_INPUT>.<day>) = (+ str.to.int(<_inpSource_>.<DOW_INPUT>.<day>) 7)
"""

# Output metamorphic relation - Equivalence
DAY_OF_WEEK_OUTPUT_MR = """
<_outFollowUp_>.<DOW_OUTPUT> = <_outSource_>.<DOW_OUTPUT>
"""
