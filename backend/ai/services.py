import re
import unicodedata
from typing import Tuple, Optional


def _normalize(text: str) -> str:
    
    text = text or ""
    text = text.lower().strip()

    
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")

 
    text = text.replace("’", "'")


    text = re.sub(r"[^a-z0-9\s']", " ", text)


    text = re.sub(r"\s+", " ", text).strip()
    return text


def analyze_text(text: str) -> Tuple[str, float, Optional[str]]:
    t = _normalize(text)

    # ---------
    # Lexiques (tu peux les enrichir facilement)
    # ---------
    POS = {
        "bon": 1.0, "bien": 0.8, "excellent": 1.6, "parfait": 1.6, "super": 1.2,
        "top": 1.1, "incroyable": 1.4, "genial": 1.3, "satisfait": 1.2,
        "rapide": 1.0, "efficace": 1.1, "pro": 0.9, "professionnel": 1.0,
        "recommande": 1.4, "merci": 0.8
    }

    NEG = {
        "mauvais": 1.2, "nul": 1.2, "horrible": 1.6, "catastrophe": 1.7,
        "lent": 1.0, "decu": 1.2, "arnaque": 1.8, "pire": 1.6,
        "probleme": 1.0, "bug": 1.0, "retard": 1.1, "casse": 1.2,
        "abime": 1.2, "inutilisable": 1.6, "sav": 1.0
    }

    NEGATIONS = {"pas", "jamais", "aucun", "sans"}
    INTENSIFIERS = {"tres": 1.35, "vraiment": 1.25, "tellement": 1.25, "trop": 1.2}
    DOWNTONERS = {"un": 0.9, "peu": 0.9, "plutot": 0.9, "assez": 0.9}

    # Expressions multi-mots (plus réalistes)
    PHRASES_POS = {
        "rapport qualite prix": 1.2,
        "service client au top": 1.4,
        "livraison rapide": 1.2,
        "tres bonne qualite": 1.3,
    }
    PHRASES_NEG = {
        "livraison en retard": 1.4,
        "service client nul": 1.6,
        "tres mauvaise qualite": 1.6,
        "ne fonctionne pas": 1.5,
        "pas recommande": 1.6,
    }

    # ---------
    # Scoring (phrases + mots avec negation/intensité)
    # ---------
    pos_score = 0.0
    neg_score = 0.0

   
    t_work = t
    for p, w in PHRASES_POS.items():
        if p in t_work:
            pos_score += w
            t_work = t_work.replace(p, " ")
    for p, w in PHRASES_NEG.items():
        if p in t_work:
            neg_score += w
            t_work = t_work.replace(p, " ")

    tokens = t_work.split()

  
    i = 0
    while i < len(tokens):
        w = tokens[i]

       
        mult = 1.0
        if i > 0 and tokens[i - 1] in INTENSIFIERS:
            mult *= INTENSIFIERS[tokens[i - 1]]

 
        if i > 1 and tokens[i - 2] == "un" and tokens[i - 1] == "peu":
            mult *= 0.85
        elif i > 0 and tokens[i - 1] in DOWNTONERS:
            mult *= 0.9

    
        negated = False
        window_start = max(0, i - 3)
        if any(tok in NEGATIONS for tok in tokens[window_start:i]):
            negated = True

     
        if w in POS:
            val = POS[w] * mult
            if negated:
                neg_score += val * 1.05  
            else:
                pos_score += val

        elif w in NEG:
            val = NEG[w] * mult
            if negated:
                pos_score += val * 0.9  
            else:
                neg_score += val

        i += 1

    # ---------
    # Décision sentiment + score 0..1 + seuil neutral
    # ---------
    total = pos_score + neg_score
    if total == 0:
        sentiment = "NEUTRAL"
        score = 0.5
    else:
        
        raw = pos_score / total

       
        if abs(pos_score - neg_score) < 0.35:
            sentiment = "NEUTRAL"
        elif pos_score > neg_score:
            sentiment = "POSITIVE"
        else:
            sentiment = "NEGATIVE"

        score = max(0.0, min(1.0, raw))

    # ---------
    # Topics (plus réalistes)
    # ---------
    topics = set()

    # prix
    if any(k in t for k in ["prix", "cher", "chere", "promo", "remise", "rapport qualite prix"]):
        topics.add("prix")

    # livraison / logistique
    if any(k in t for k in ["livraison", "livreur", "colis", "retard", "expedition", "transport"]):
        topics.add("livraison")

    # qualité / produit
    if any(k in t for k in ["qualite", "produit", "casse", "abime", "defaut", "fragile", "solide"]):
        topics.add("qualité")

    # service / support
    if any(k in t for k in ["service", "support", "sav", "assistance", "reponse", "contact"]):
        topics.add("service")

    # paiement / remboursement
    if any(k in t for k in ["remboursement", "rembourser", "paiement", "facture", "cb", "carte"]):
        topics.add("paiement")

    topics_str = ", ".join(sorted(topics)) if topics else None
    return sentiment, float(score), topics_str
