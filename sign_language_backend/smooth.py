NEED = 3
last = None
count = 0

def stable(letter):
    global last, count
    if letter is None:
        last, count = None, 0
        return "-"
    if letter == last:
        count += 1
    else:
        last, count = letter, 1
    return letter if count >= NEED else "-"
