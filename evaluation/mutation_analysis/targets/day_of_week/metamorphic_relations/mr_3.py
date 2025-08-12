# Metamorphic Relation #3: Next day of the week
# If the day of the week is shifted by 1 day, the output should be the next day of the week.

# Input metamorphic relation - 1-day shift
DAY_OF_WEEK_INPUT_MR = """
<_inpFollowUp_>.<DOW_INPUT>.<month> = <_inpSource_>.<DOW_INPUT>.<month>
and <_inpFollowUp_>.<DOW_INPUT>.<year> = <_inpSource_>.<DOW_INPUT>.<year>
and str.to.int(<_inpFollowUp_>.<DOW_INPUT>.<day>) = (+ str.to.int(<_inpSource_>.<DOW_INPUT>.<day>) 1)
"""

# Output metamorphic relation - Next day of the week
DAY_OF_WEEK_OUTPUT_MR = """
<_outSource_>.<DOW_OUTPUT> = "Saturday" implies <_outFollowUp_>.<DOW_OUTPUT> = "Sunday"
and <_outSource_>.<DOW_OUTPUT> = "Sunday" implies <_outFollowUp_>.<DOW_OUTPUT> = "Monday"
and <_outSource_>.<DOW_OUTPUT> = "Monday" implies <_outFollowUp_>.<DOW_OUTPUT> = "Tuesday"
and <_outSource_>.<DOW_OUTPUT> = "Tuesday" implies <_outFollowUp_>.<DOW_OUTPUT> = "Wednesday"
and <_outSource_>.<DOW_OUTPUT> = "Wednesday" implies <_outFollowUp_>.<DOW_OUTPUT> = "Thursday"
and <_outSource_>.<DOW_OUTPUT> = "Thursday" implies <_outFollowUp_>.<DOW_OUTPUT> = "Friday"
and <_outSource_>.<DOW_OUTPUT> = "Friday" implies <_outFollowUp_>.<DOW_OUTPUT> = "Saturday"
"""
