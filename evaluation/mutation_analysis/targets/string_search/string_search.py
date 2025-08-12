def string_search(T, P):
    """Perform a string search using the Knuth-Morris-Pratt algorithm.

    Instead of returning the entire list of matching positions, this function
    returns only the first matching position. If no match is found, it returns -1.
    
    KMP search main algorithm: String -> String -> Int.
    Return the first matching position of pattern string P in T.

    Args:
        T (str): The text to search in.
        P (str): The pattern to search for.

    Returns:
        int: The index of the first occurrence of the pattern in the text, or -1 if not found.
    """
    # Create the partial match table (inline)
    part = [0]
    for i in range(1, len(P)):
        j = part[i - 1]
        while j > 0 and P[j] != P[i]:
            j = part[j - 1]
        part.append(j + 1 if P[j] == P[i] else j)

    ret = []
    j = 0
    for i in range(len(T)):
        while j > 0 and T[i] != P[j]:
            j = part[j - 1]
        if T[i] == P[j]:
            j += 1
        if j == len(P):
            ret.append(i - (j - 1))
            j = part[j - 1]
    if len(ret) > 0:
        return ret[0]
    return -1
