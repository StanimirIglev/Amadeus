# Metamorphic Relation #1: 400-year shift
# In the Gregorian calendar, the day of the week repeats every 400 years exactly.
# Thus, if the input date is shifted by 400 years, the day of the week remains the same.

# Input metamorphic relation - 400-year shift
DAY_OF_WEEK_INPUT_MR = """
<_inpFollowUp_>.<DOW_INPUT>.<day> = <_inpSource_>.<DOW_INPUT>.<day> and
<_inpFollowUp_>.<DOW_INPUT>.<month> = <_inpSource_>.<DOW_INPUT>.<month> and 
str.to.int(<_inpFollowUp_>.<DOW_INPUT>.<year>) = str.to.int(<_inpSource_>.<DOW_INPUT>.<year>) + 400
"""

# Output metamorphic relation - Equivalence
DAY_OF_WEEK_OUTPUT_MR = """
<_outFollowUp_>.<DOW_OUTPUT> = <_outSource_>.<DOW_OUTPUT>
"""
