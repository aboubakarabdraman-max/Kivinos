"""Télécharge toutes les études HAL sur le Maroc (depuis 2020) dans un fichier local, une étude par ligne."""
import json, os, sys, time, urllib.parse, urllib.request
sortie = sys.argv[1]
q = {"q": "title_t:(maroc OR morocco OR marocain OR marocaine OR marocains OR marocaines OR moroccan)",
     "wt": "json", "rows": "500", "sort": "docid asc",
     "fl": "docid,title_s,abstract_s,uri_s,docType_s,submittedDate_s,producedDate_s,keyword_s,domain_s"}
fq = ["producedDateY_i:[2020 TO *]", "submittedDate_tdate:[2020-01-01T00:00:00Z TO *]"]
curseur, docs = "*", []
while True:
    p = list(q.items()) + [("fq", x) for x in fq] + [("cursorMark", curseur)]
    url = "https://api.archives-ouvertes.fr/search/?" + urllib.parse.urlencode(p)
    for essai in range(4):
        try:
            r = json.load(urllib.request.urlopen(url, timeout=60)); break
        except Exception as e:
            if essai == 3: raise
            time.sleep(3 * (essai + 1))
    docs += r["response"]["docs"]
    if r["nextCursorMark"] == curseur: break
    curseur = r["nextCursorMark"]; time.sleep(1)
docs.sort(key=lambda d: (d["submittedDate_s"], int(d["docid"])))
with open(sortie, "w") as f:
    for d in docs: f.write(json.dumps(d, ensure_ascii=False) + "\n")
print(r["response"]["numFound"], len(docs), len({d["docid"] for d in docs}))
