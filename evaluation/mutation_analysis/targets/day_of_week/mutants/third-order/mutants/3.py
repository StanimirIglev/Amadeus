def day_of_week(day, month, year):
    """Uses Zeller's Congruence to calculate the day of the week for a given date.

    Args:
        day (int): an integer representing the day.
        month (int): an integer representing the month.
        year (int): an integer representing the year.

    Returns:
        str: The day of the week as a string.
    """
    days = [
        "Saturday",
        "Sunday",
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
    ]

    if not (month < 3):
        month += 12
        year -= 1
    c = year // 100
    y = year % 100
    w = (
        ((((((13 // (month - 1)) // 5) + (y // 4)) + (c // 4)) + day) + y) - (2 * c)
    ) % 7
    return days[w]
