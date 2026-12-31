"""Construit resumes/hal.jsonl (ou resumes/hal-LOT.jsonl si LOT est donné) : une ligne par étude dont le résumé a été relevé
dans HAL (fichiers resumes/lot-*.json), complétée par le titre, l'adresse et le
jour déjà présents dans la fiche. Usage : python3 -I mkhal.py REPO_EQUIPE DOSSIER [LOT]"""
import glob, json, os, sys
repo, base = sys.argv[1], sys.argv[2]
lot = sys.argv[3] if len(sys.argv) > 3 else None
F = {}
for p in sorted(glob.glob(repo + "/fiches/*.json")):
    for x in json.load(open(p)): F[x["cle"]] = x
out, vus = [], set()
for p in ([base + "/resumes/lot-%s.json" % lot] if lot else sorted(glob.glob(base + "/resumes/lot-*.json"))):
    for r in json.load(open(p)):
        d = str(r["docid"]); x = F.get("hal:" + d)
        if not x or d in vus: continue
        vus.add(d)
        ab = [a for a in (r.get("abstract_s") or []) if a and a.strip()]
        e = {"docid": d, "title_s": [x["etude"]], "uri_s": x["source"].split("\n")[0].strip(),
             "submittedDate_s": x["jour"] + " 00:00:00", "docType_s": "?"}
        if ab: e["abstract_s"] = ab
        out.append(e)
dest = base + ("/resumes/hal-%s.jsonl" % lot if lot else "/resumes/hal.jsonl")
with open(dest, "w") as f:
    for e in out: f.write(json.dumps(e, ensure_ascii=False) + "\n")
print(len(out), "études dans", dest)
