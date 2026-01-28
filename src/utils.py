import re
from collections import Counter

buffer = []

def placa_valida(p):
    return (
        re.match(r'^[A-Z]{3}[0-9]{3}$', p) or
        re.match(r'^[A-Z]{3}[0-9]{2}[A-Z]$', p)
    )

def votar(placa):
    buffer.append(placa)
    if len(buffer) >= 5:
        final = Counter(buffer).most_common(1)[0][0]
        buffer.clear()
        return final
    return None