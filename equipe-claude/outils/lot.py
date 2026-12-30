"""Aide pour écrire un lot : jour, étude et adresse HAL sont remplis à partir de hal.jsonl."""
import json, os
HAL = os.environ.get("HAL", "/tmp/claude-0/s/479101840575/scratchpad/hal.jsonl")
K = {d["docid"]: d for d in map(json.loads, open(HAL))}
LOT = []
RELU = "Relu par l'équipe Claude seulement. Point faible : "
def fiche(id, titre, secteur, nature, interet, faible, contenu, web=(), ville="", chiffres=""):
    d = K[id]
    LOT.append(dict(cle="hal:" + id, outil="hal", jour=d["submittedDate_s"][:10], equipe="Claude", titre=titre, contenu=contenu.strip(), secteur=secteur, nature=nature, statut="a_verifier", interet=interet, critique=RELU + faible, etude=d["title_s"][0], source="\n".join([d["uri_s"], *web]), ville=ville, chiffres=chiffres))
def court(id, titre, secteur, interet, savoir, raison, **k):
    fiche(id, titre, secteur, "fait", interet, "", savoir + "\n\n## Pourquoi une fiche courte ?\n" + raison, **k)
    LOT[-1]["critique"] = "Fiche courte : tri seulement, sans recherche web ni vérificateur."
def ecrire(p): json.dump(LOT, open(p, "w"), ensure_ascii=False, indent=1); print(len(LOT), "écrites")
