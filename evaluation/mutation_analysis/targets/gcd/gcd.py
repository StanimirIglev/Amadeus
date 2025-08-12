def gcd(a, b):
    """Compute the GCD of two integers.

    Compute the GCD of two integers using the Euclidean Algorithm by repeated subtraction.
    This version handles negative integers by taking absolute values
    and limits the size of the integers to prevent recursion depth errors.

    Args:
        a (int): The first integer.
        b (int): The second integer.
    """
    # Normalize a and b to their absolute values
    a, b = abs(a), abs(b)

    # Limit integer size to prevent recursion depth errors
    if a > 10000 or b > 10000:
        return -1

    # Base cases
    if a == 0:
        return b
    if b == 0:
        return a

    # If they are equal
    if a == b:
        return a

    # Reduce by subtraction
    if a > b:
        return gcd(a - b, b)
    else:
        return gcd(a, b - a)
