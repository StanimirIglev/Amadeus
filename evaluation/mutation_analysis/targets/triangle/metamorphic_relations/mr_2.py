# Metamorphic Relation #2: Permutation of Sides

# Reordering the side lengths should not change the classification, area, and perimeter.

# Input metamorphic relation - Permutation
TRIANGLE_INPUT_MR = """
    amd.permute(<_inpFollowUp_>.<Triangle_INPUT>, <_inpSource_>.<Triangle_INPUT>, "<int>")
"""

# Output metamorphic relation - Equivalence
TRIANGLE_OUTPUT_MR = """
    <_outFollowUp_>.<Triangle_OUTPUT>.<type> = <_outSource_>.<Triangle_OUTPUT>.<type>
    and str.to.int(<_outFollowUp_>.<Triangle_OUTPUT>.<perimeter>) = str.to.int(<_outSource_>.<Triangle_OUTPUT>.<perimeter>)
    and str.to.int(<_outFollowUp_>.<Triangle_OUTPUT>.<area>) = str.to.int(<_outSource_>.<Triangle_OUTPUT>.<area>)
"""
