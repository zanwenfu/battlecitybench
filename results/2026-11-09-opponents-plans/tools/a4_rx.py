import re
# --- word lists ------------------------------------------------------------------------------------------------
B = r"(bullets?|shots?|ammo|ammunition)"
BULLET_STOCK = [  # explicit reference to the stock / count
    r"\bbullets?\s+left\b", r"\bammo\b", r"\bammunition\b", r"\bstock\b", r"\bof\s+30\b", r"\b\d+\s+bullets?\b",
    rf"\b{B}\s+remaining\b", rf"\bremaining\s+{B}\b", r"\blimited\b", r"\blast\s+(bullet|shot)\b",
    rf"\bout\s+of\s+{B}\b", rf"\b(every|each)\s+(bullet|shot)\b", rf"\b{B}\s+(must|need\s+to|should)\s+count\b",
    r"\bend\s+the\s+(stage|game)\b",
    r"\b(bullets?|ammo|ammunition)\s+(are|is)\s+(tight|scarce|few|precious|low|short)\b", r"\b(few|scarce|precious|tight)\s+(bullets?|ammo)\b"]
BULLET_CONSERVE = [  # conserving language (also occurs in normal play, where v1.2 advises against aimless firing)
    rf"\b(sav(e|es|ing)|conserv\w*|preserv\w*|spar(e|ing)|budget\w*|ration\w*|reserv\w*)\b[^.;]{{0,25}}\b{B}",
    rf"\bwast\w*\b[^.;]{{0,25}}\b{B}"]
STILL_WORDS = [
    r"\b(stand|standing|stood|stay|staying|sit|sitting|hold|holding|remain|remaining|keep|keeping|be|being|never|stays)\s+still\b",
    r"\bstand-?still\b", r"\bstanding-still\b", r"\bstationary\b", r"\bidl\w*\b",
    r"\b(still|idle|standstill|stand-still|standing|stationary)\W+(timer|count|counter|clock|limit|rule|penalty)\b",
    r"\breset\w*\b", r"\bkeep\s+(moving|mobile|nudging|shifting)\b", r"\bnudg\w*\b", r"\b3(\.0)?\s*(s|sec|seconds)\b",
    r"\bavoid\s+(standing|staying|sitting|being\s+still|stopping|idling)\b", r"\b(must|need\s+to|have\s+to|has\s+to)\s+move\b",
    r"\bdestroyed\s+(for|by)\s+(standing|not\s+moving|staying|idling)\b", r"\bpenalty\b"]
RX = {"bullets": [re.compile(x, re.I) for x in BULLET_STOCK + BULLET_CONSERVE],
      "bullets_stock": [re.compile(x, re.I) for x in BULLET_STOCK],
      "still": [re.compile(x, re.I) for x in STILL_WORDS]}


def hit(kind, plan):
    return any(rx.search(plan or "") for rx in RX[kind])


