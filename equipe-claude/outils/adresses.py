"""Applique le résultat d'un agent adresses : remplace les adresses fausses,
retire les introuvables. Refuse tout si une fiche touchée tombe en faute.
Usage : python3 outils/adresses.py url-03.json [url-04.json ...]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import equipe

def main(fichiers):
    rempl, retire = {}, set()
    for f in fichiers:
        for c in json.load(open(f)):
            if c["verdict"] == "fausse" and c.get("remplacement"):
                rempl[c["url"]] = c["remplacement"]
            elif c["verdict"] == "introuvable":
                retire.add(c["url"])
    k = {d["docid"]: d for d in equipe.etudes()}
    F = equipe.fichiers(); touche = set(); mal = []
    for p, lot in F.items():
        for x in lot:
            av = x["source"]
            s = []
            for l in (l.strip() for l in x["source"].split("\n")):
                if not l: continue
                if l in retire: continue
                s.append(rempl.get(l, l))
            x["source"] = "\n".join(dict.fromkeys(s))
            if x["source"] != av: touche.add(x["cle"])
    for p, lot in F.items():
        for x in lot:
            if x["cle"] in touche: mal += ["%s : %s" % (x["cle"], e) for e in equipe.erreurs(x, k)]
    if mal: sys.exit("REFUSÉ, rien n'est écrit :\n" + "\n".join(mal))
    for p, lot in F.items(): equipe.ecrire(p, lot)
    print("%d adresse(s) remplacée(s), %d retirée(s), %d fiche(s) touchée(s)" % (len(rempl), len(retire), len(touche)))

main(sys.argv[1:])
