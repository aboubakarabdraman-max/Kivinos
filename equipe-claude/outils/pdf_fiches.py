"""Bilan et PDF des fiches HAL. Usage : python3 -I pdf_fiches.py REPO_EQUIPE SORTIE_DOSSIER"""
import glob, json, re, sys, collections, datetime
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("S", D + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("SB", D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("SI", D + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("SBI", D + "DejaVuSans-Bold.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("S", normal="S", bold="SB", italic="SI", boldItalic="SBI")
repo, out = sys.argv[1], sys.argv[2]
F = [x for p in sorted(glob.glob(repo + "/fiches/*.json")) for x in json.load(open(p))]
def etat(x):
    if x["equipe"] == "Claude" and not x["critique"].startswith("Attaquée"): return "attente"
    return {"verifie": "verifie", "rejete": "rejete"}.get(x["statut"], "doute")
NOM = {"verifie": "Vérifiée", "doute": "Attaquée, un doute reste", "rejete": "Rejetée", "attente": "Pas encore vérifiée"}
COUL = {"verifie": "#1b7f3b", "doute": "#b06d00", "rejete": "#b3261e", "attente": "#5f6368"}
c = collections.Counter(etat(x) for x in F)
court = sum(1 for x in F if etat(x) == "attente" and x["critique"].startswith("Fiche courte"))
notes = [int(m.group(1)) for x in F for m in [re.search(r"note (\d+)/10", x["critique"])] if m and x["equipe"] == "Claude"]
sect = collections.defaultdict(collections.Counter)
for x in F: sect[x["secteur"]][etat(x)] += 1
ss = dict(fontName="S", fontSize=9.5, leading=13.5)
st = {"t": ParagraphStyle("t", fontName="SB", fontSize=20, leading=25, spaceAfter=10),
      "h": ParagraphStyle("h", fontName="SB", fontSize=14, leading=18, spaceBefore=12, spaceAfter=6),
      "p": ParagraphStyle("p", **ss, spaceAfter=5), "li": ParagraphStyle("li", **ss, leftIndent=12, bulletIndent=2, spaceAfter=2),
      "ft": ParagraphStyle("ft", fontName="SB", fontSize=11.5, leading=15, spaceBefore=4),
      "m": ParagraphStyle("m", fontName="S", fontSize=8, leading=10.5, textColor=colors.HexColor("#5f6368")),
      "fh": ParagraphStyle("fh", fontName="SB", fontSize=9.5, leading=13, spaceBefore=4),
      "fp": ParagraphStyle("fp", fontName="S", fontSize=8.8, leading=12, spaceAfter=2),
      "fl": ParagraphStyle("fl", fontName="S", fontSize=8.8, leading=12, leftIndent=10, spaceAfter=1),
      "u": ParagraphStyle("u", fontName="S", fontSize=7.5, leading=9.5, textColor=colors.HexColor("#1a5fb4"))}
def md(s):
    s = escape(s); s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s); return s
def tab(rows, w):
    t = Table(rows, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "S", 8.8), ("FONT", (0, 0), (-1, 0), "SB", 8.8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#bbbbbb")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    return t
P = lambda s, k="p": Paragraph(s, st[k])
def bilan():
    n = len(F); att = n - c["attente"]
    b = [P("Fiches HAL sur le Maroc : bilan au 31 décembre 2026", "t"),
         P("Chaque fiche transforme une étude déposée sur HAL depuis 2020 en savoir simple. Un agent contre relit ensuite l'étude et la fiche pour y chercher les fautes, puis la fiche est corrigée. Ce bilan dit où en est cette vérification."),
         P("L'essentiel", "h"),
         P("• <b>%d fiches</b> au total, une par étude HAL." % n, "li"),
         P("• <b>%d fiches relues</b> (%d %%) : %d attaquées par l'agent contre et %d anciennes fiches de n8n relues à part. Parmi elles, %d vérifiées, %d avec un doute qui reste, %d rejetée." % (att, round(100 * att / n), len(notes), att - len(notes), c["verifie"], c["doute"], c["rejete"]), "li"),
         P("• <b>%d fiches pas encore vérifiées</b> (%d %%), dont %d fiches courtes et %d fiches complètes. Elles sont dans ce PDF, mais marquées en gris : à lire avec prudence." % (c["attente"], round(100 * c["attente"] / n), court, c["attente"] - court), "li"),
         P("• Note moyenne donnée par l'agent contre avant correction : <b>%s/10</b> sur %d fiches notées." % (str(round(sum(notes) / len(notes), 1)).replace(".", ","), len(notes)), "li"),
         P("• Il reste environ <b>%d paquets de 30 fiches</b> pour tout vérifier." % -(-c["attente"] // 30), "li"),
         P("Les quatre états d'une fiche", "h"),
         tab([["État", "Fiches", "Ce que ça veut dire"],
              ["Vérifiée", c["verifie"], Paragraph("Le résumé de l'étude a été lu, les fautes trouvées sont corrigées.", st["fp"])],
              ["Attaquée, un doute reste", c["doute"], Paragraph("Corrigée, mais une source n'a pas pu être contrôlée ou seul le titre de l'étude est connu.", st["fp"])],
              ["Rejetée", c["rejete"], Paragraph("Travail vide ou trompeur.", st["fp"])],
              ["Pas encore vérifiée", c["attente"], Paragraph("Écrite par l'équipe Claude, pas encore relue par l'agent contre.", st["fp"])]], [5 * cm, 2 * cm, 9.5 * cm]),
         P("Par secteur", "h")]
    rows = [["Secteur", "Total", "Vérifiées", "Doute", "Rejetées", "En attente"]]
    for s, k in sorted(sect.items(), key=lambda kv: -sum(kv[1].values())):
        rows.append([s, sum(k.values()), k["verifie"], k["doute"], k["rejete"], k["attente"]])
    b += [tab(rows, [5.6 * cm, 1.8 * cm, 2.1 * cm, 1.7 * cm, 1.9 * cm, 2.1 * cm]),
          P("Les fautes que l'agent contre trouve le plus souvent", "h")]
    for f in ["<b>Un résultat déclaré absent alors que le résumé le donne.</b> La fiche réclame un chiffre qui est déjà dans l'étude. C'est la faute la plus fréquente, et la plus coûteuse.",
              "<b>Une source web qui ne porte pas le fait annoncé.</b> L'adresse existe, mais la page dit autre chose, ou le chiffre vient d'un autre article.",
              "<b>Un chiffre au mauvais périmètre ou à la mauvaise date.</b> Un total d'une seule aide donné pour tout un programme, un trimestre donné comme une année.",
              "<b>Un mot qui change le sens</b>, ou un titre qui dit l'inverse de l'étude.",
              "<b>Une phrase marquée (étude) qui va plus loin que le résumé</b>, ou une corrélation présentée comme une cause.",
              "<b>Un conseil</b> (santé, sécurité, droit) : une fiche rapporte une recherche, elle ne dit pas quoi faire. Ces phrases sont remplacées par un renvoi aux autorités.",
              "<b>Un renvoi vers une fiche voisine qui n'existe pas</b> : dix cas dans les trois derniers paquets."]:
        b.append(P("• " + f, "li"))
    b += [P("Comment lire une fiche", "h"),
          P("Chaque phrase porte sa source : <b>(étude)</b> si le résumé de l'étude le dit, <b>(titre)</b> si seul le titre est connu, <b>(web : site)</b> si une page web le dit, <b>(déduction)</b> pour un raisonnement de l'équipe. « Non trouvé » veut dire que l'information n'a pas été trouvée, pas qu'elle n'existe pas."),
          P("Les fiches sont rangées par état : d'abord les vérifiées, puis celles où un doute reste, puis les rejetées, et enfin celles pas encore vérifiées. Dans chaque partie, elles suivent la date de dépôt sur HAL.")]
    return b
def fiche(x):
    e = etat(x)
    h = [P(md(x["titre"]), "ft"),
         P('<font color="%s"><b>%s</b></font> · %s · déposée le %s · %s · intérêt %s/10%s' % (COUL[e], NOM[e], x["cle"], x["jour"], escape(x["secteur"]), x["interet"], (" · " + escape(x["ville"])) if x["ville"] else ""), "m"),
         P("Étude : " + escape(x["etude"]), "m")]
    body = []
    for l in x["contenu"].split("\n"):
        l = l.strip()
        if not l: continue
        if l.startswith("## "): body.append(P(md(l[3:]), "fh"))
        elif l.startswith("- ") or re.match(r"^\d+\. ", l): body.append(P(md(l), "fl"))
        else: body.append(P(md(l), "fp"))
    if x["chiffres"].strip():
        body.append(P("Chiffres", "fh")); body += [P(md(l), "fl") for l in x["chiffres"].split("\n") if l.strip()]
    body.append(P("Vérification : " + md(x["critique"]), "m"))
    body += [P(escape(u), "u") for u in x["source"].split("\n") if u.strip()]
    return [KeepTogether(h + body[:2])] + body[2:] + [Spacer(1, 10)]
def pied(cv, doc):
    cv.saveState(); cv.setFont("S", 7.5); cv.setFillColor(colors.HexColor("#777777"))
    cv.drawString(2 * cm, 1.2 * cm, "Fiches HAL sur le Maroc · bilan du 31 décembre 2026"); cv.drawRightString(A4[0] - 2 * cm, 1.2 * cm, str(doc.page)); cv.restoreState()
def build(path, story, title):
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm, title=title, author="Équipe Claude")
    doc.build(story, onFirstPage=pied, onLaterPages=pied)
build(out + "/bilan-fiches-hal.pdf", bilan(), "Bilan des fiches HAL")
story = bilan()
for e, t in [("verifie", "Partie 1 : fiches vérifiées"), ("doute", "Partie 2 : fiches attaquées où un doute reste"), ("rejete", "Partie 3 : fiches rejetées"), ("attente", "Partie 4 : fiches pas encore vérifiées par l'agent contre")]:
    l = sorted((x for x in F if etat(x) == e), key=lambda x: (x["jour"], x["cle"]))
    story += [PageBreak(), P(t, "t"), P("%d fiches." % len(l) + (" À lire avec prudence : aucune relecture contre n'a encore été faite." if e == "attente" else ""))]
    for x in l: story += fiche(x)
build(out + "/toutes-les-fiches-hal.pdf", story, "Toutes les fiches HAL")
print(dict(c), court, len(notes))
