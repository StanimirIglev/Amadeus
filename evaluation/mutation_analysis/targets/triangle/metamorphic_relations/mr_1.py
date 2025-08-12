# Metamorphic Relation #1: Uniform Scaling
# If $(a, b, c)$ is a valid triangle,
# then $(ka, kb, kc)$ is also a valid triangle for any positive integer $k$.
# Furthermore, the type of the triangle remains the same
# (i.e. scalene, isosceles, or equilateral),
# the area is scaled by k^2, and the perimeter is scaled by k.

# NOTE: Below we apply scale transformation for $k=2$,
# i.e., double the sides of the triangle.
# Once we have placeholders we can use random $k$.


# Input metamorphic relation - Scale
TRIANGLE_INPUT_MR = """
    str.to.int(<_inpFollowUp_>.<Triangle_INPUT>.<a>) = str.to.int(<_inpSource_>.<Triangle_INPUT>.<a>) * 2
    and str.to.int(<_inpFollowUp_>.<Triangle_INPUT>.<b>) = str.to.int(<_inpSource_>.<Triangle_INPUT>.<b>) * 2
    and str.to.int(<_inpFollowUp_>.<Triangle_INPUT>.<c>) = str.to.int(<_inpSource_>.<Triangle_INPUT>.<c>) * 2
"""

# Output metamorphic relation - Scaled Equivalence
TRIANGLE_OUTPUT_MR = """
    <_outFollowUp_>.<Triangle_OUTPUT>.<type> = <_outSource_>.<Triangle_OUTPUT>.<type>
    and str.to.int(<_outFollowUp_>.<Triangle_OUTPUT>.<perimeter>) = str.to.int(<_outSource_>.<Triangle_OUTPUT>.<perimeter>) * 2
    and str.to.int(<_outFollowUp_>.<Triangle_OUTPUT>.<area>) >= str.to.int(<_outSource_>.<Triangle_OUTPUT>.<area>) * 4
"""
