"""Suivi local des fiches. Usage :
  etat                      où en est le travail
  suite N                   affiche les N prochaines études sans fiche (ordre de dépôt)
  ajouter lot.json          contrôle puis ajoute un lot de fiches
  refaire lot.json          contrôle puis remplace des fiches qui existent déjà
  verifier                  repasse le contrôle automatique sur toutes les fiches
  attente [N]               fiches qui attendent l'agent contre
  paire cle [cle...]        étude d'origine + fiche, pour l'agent contre
  corriger contre.json      applique les corrections de l'agent contre (tout ou rien)
"""
import glob, json, os, re, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAL = os.environ.get("HAL", "/tmp/claude-0/s/479101840575/scratchpad/hal.jsonl")
CHAMPS = ["cle", "outil", "jour", "equipe", "titre", "contenu", "secteur", "nature", "statut", "interet", "critique", "etude", "source", "ville", "chiffres"]
SECTEURS = ["Marché en général", "Technologie", "Agriculture et alimentation", "Industrie", "Commerce et distribution", "Tourisme", "Santé", "Éducation et formation", "Énergie et eau", "Finance", "Transport et logistique", "Immobilier et construction"]
LETTRES = {"2": ["two", "deux"], "3": ["three", "trois"], "4": ["four", "quatre"], "5": ["five", "cinq"], "6": ["six"], "7": ["seven", "sept"], "8": ["eight", "huit"], "9": ["nine", "neuf"], "10": ["ten", "dix"], "12": ["twelve", "douze"], "14": ["fourteen", "quatorze"], "15": ["fifteen", "quinze"], "20": ["twenty", "vingt"], "30": ["thirty", "trente"], "35": ["thirtyfive", "trentecinq"], "40": ["forty", "quarante"], "50": ["fifty", "cinquante"]}
U = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
D = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def anglais(n):
    """181 -> onehundredeightyone (sans espace, tiret ni « and »)"""
    n = int(n)
    if n < 20: return U[n]
    if n < 100: return D[n // 10] + (U[n % 10] if n % 10 else "")
    if n < 1000: return U[n // 100] + "hundred" + (anglais(n % 100) if n % 100 else "")
    return "\0"
def etudes(): return [json.loads(l) for l in open(HAL)]
def fichiers(): return {p: json.load(open(p)) for p in sorted(glob.glob(ICI + "/fiches/*.json"))}
def fiches(): return {x["cle"]: x for l in fichiers().values() for x in l}
def ecrire(p, l):
    json.dump(l, open(p + ".tmp", "w"), ensure_ascii=False, indent=1); os.replace(p + ".tmp", p)
def attend(x): return x["equipe"] == "Claude" and not x["critique"].startswith("Attaquée")
def un(v): return v[0] if isinstance(v, list) and v else (v or "")
def montre(d, n=2600):
    r = " / ".join(d.get("abstract_s") or []) if len(un(d.get("abstract_s"))) < 200 else un(d.get("abstract_s"))
    return "### hal:%s | %s | %s | %s\nT: %s\nR: %s" % (d["docid"], d["submittedDate_s"][:10], d["docType_s"], d["uri_s"], un(d["title_s"]), re.sub(r"\s+", " ", r)[:n] or "ABSENT")
def erreurs(x, connues):
    e = []
    if set(x) != set(CHAMPS): e.append("champs %s" % (set(x) ^ set(CHAMPS)))
    if x["cle"][4:] not in connues: e.append("étude inconnue")
    if x["secteur"] not in SECTEURS: e.append("secteur " + x["secteur"])
    if x["nature"] not in ("fait", "deduction", "idee"): e.append("nature")
    if x["statut"] not in ("a_verifier", "verifie", "rejete", "echec"): e.append("statut")
    if not isinstance(x["interet"], int) or not 0 <= x["interet"] <= 10: e.append("interet")
    d = connues.get(x["cle"][4:])
    if d and x["jour"] != d["submittedDate_s"][:10]: e.append("jour, attendu " + d["submittedDate_s"][:10])
    if d and d["uri_s"] not in x["source"]: e.append("adresse HAL absente")
    if d and not d.get("abstract_s") and re.search(r"\(étude", x["contenu"]): e.append("(étude) alors que le résumé est absent")
    if re.search(r"\(web", x["contenu"]) and x["source"].count("http") < 2: e.append("(web) sans source web")
    # Chaque nombre du champ chiffres doit exister dans le résumé ou le titre.
    if d:
        t = re.sub(r"[\s,.\u202f\u00a0]", "", " ".join(d["title_s"] + (d.get("abstract_s") or [])))
        for n in (m for l in x["chiffres"].split("\n") for m in re.findall(r"\d[\d .,\u202f\u00a0]*", l.split(" : ")[-1])):
            v = re.sub(r"[\s,.\u202f\u00a0]", "", n)
            if v not in t and not any(m in re.sub("-|and", "", t.lower()) for m in LETTRES.get(v, []) + ([anglais(v)] if v.isdigit() else [])): e.append("chiffre absent du résumé : " + n.strip())
    return e
def main(a):
    if not a or a[0] == "etat":
        f, t = fiches(), etudes(); r = [d for d in t if "hal:" + d["docid"] not in f]
        c = [x for x in f.values() if x["equipe"] == "Claude"]
        print("études %d | fiches %d (Claude %d, n8n %d) | restent %d | attendent l'agent contre %d | vérifiées %d | prochain jour %s" % (len(t), len(f), len(c), len(f) - len(c), len(r), sum(map(attend, c)), sum(x["statut"] == "verifie" for x in c), r[0]["submittedDate_s"][:10] if r else "FINI"))
    elif a[0] == "suite":
        f = fiches(); r = [d for d in etudes() if "hal:" + d["docid"] not in f][:int(a[1])]
        print("\n\n".join(montre(d) for d in r))
    elif a[0] == "ajouter":
        lot = json.load(open(a[1])); k = {d["docid"]: d for d in etudes()}; f = fiches(); mal = 0
        for x in lot:
            e = erreurs(x, k) + (["déjà faite"] if x["cle"] in f else [])
            if e: mal += 1; print(x["cle"], e)
        if mal: sys.exit("REFUSÉ : %d fiches à revoir" % mal)
        n = "%s_%s.json" % (min(x["jour"] for x in lot), lot[0]["cle"][4:]); ecrire(ICI + "/fiches/" + n, lot); print("ajouté", len(lot), n); main(["etat"])
    elif a[0] == "refaire":
        lot = json.load(open(a[1])); k = {d["docid"]: d for d in etudes()}; F = fichiers(); ou = {x["cle"]: x for l in F.values() for x in l}; mal = 0
        for x in lot:
            e = erreurs(x, k) + ([] if x["cle"] in ou else ["fiche absente"])
            if e: mal += 1; print(x["cle"], e)
        if mal: sys.exit("REFUSÉ : %d fiches à revoir" % mal)
        neuf = {x["cle"]: x for x in lot}
        for p, l in F.items():
            if any(x["cle"] in neuf for x in l): ecrire(p, [neuf.get(x["cle"], x) for x in l])
        print("refaites", len(lot)); main(["etat"])
    elif a[0] == "verifier":
        k = {d["docid"]: d for d in etudes()}; n = 0
        for x in fiches().values():
            e = erreurs(x, k)
            if e: n += 1; print(x["cle"], x["equipe"], e)
        print("%d fiche(s) en faute" % n)
    elif a[0] == "attente":
        l = [x["cle"] for x in fiches().values() if attend(x)]; print(len(l), " ".join(l[:int(a[1]) if len(a) > 1 else None]))
    elif a[0] == "paire":
        k = {d["docid"]: d for d in etudes()}; f = fiches()
        for c in a[1:]: print("=" * 60 + "\n" + montre(k[c[4:]], 9000) + "\n--- FICHE\n" + json.dumps(f[c], ensure_ascii=False, indent=0) + "\n")
    elif a[0] == "corriger":
        lot = json.load(open(a[1])); F = fichiers(); ou = {x["cle"]: x for l in F.values() for x in l}; k = {d["docid"]: d for d in etudes()}; mal = []
        for c in lot:
            x = ou[c["cle"]]; 
            for r in c.get("remplacements") or []:
                n = x["contenu"].count(r["avant"]) if r["avant"] else 0
                if n != 1: mal.append("%s : trouvé %d fois : %s" % (c["cle"], n, r["avant"][:80])); continue
                x["contenu"] = x["contenu"].replace(r["avant"], r["apres"])
            for q, v in (c.get("autres_champs") or {}).items():
                if q in CHAMPS and v is not None: x[q] = v
            if c.get("interet_conseille") is not None: x["interet"] = int(c["interet_conseille"])
            resume = bool(k.get(c["cle"][4:], {}).get("abstract_s"))
            x["statut"] = "rejete" if c["verdict"] == "a_rejeter" else "verifie" if resume and not c.get("doute") else "a_verifier"
            x["critique"] = "Attaquée par l'agent contre : note %s/10%s. %s" % (c["note"], "" if c["verdict"] == "accepte" else " avant correction", c.get("reste") or c["critique"])
            mal += ["%s : %s" % (c["cle"], e) for e in erreurs(x, k)]
        if mal: sys.exit("REFUSÉ, rien n'est écrit :\n" + "\n".join(mal))
        for p, l in F.items(): ecrire(p, l)
        print("corrigées", len(lot)); main(["etat"])
main(sys.argv[1:])
