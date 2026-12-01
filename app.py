import argparse
import csv
from dataclasses import asdict, dataclass
from decimal import Decimal, InvalidOperation
from io import StringIO
import re
import unicodedata
from urllib.parse import urlparse
import streamlit as st

MMA = "https://medicament.ma/medicament/"
PARA = "https://generique.medicament.ma/medicament/1196-doliprane-500-mg-comprim-scable"
D_LIST = "https://medicament.ma/listing-des-medicaments/page/11/?lettre=D"
O_LIST = "https://medicament.ma/listing-des-medicaments/page/4/?lettre=O"
AMOX1 = "https://generique.medicament.ma/medicament/1463-neomox-1-g-comprim-dispersible"
AMOX5 = "https://generique.medicament.ma/medicament/5714-streptocid-500-mg-comprim-dispersible"


@dataclass(frozen=True)
class Medicine:
    nom: str
    molecule: str
    dosage: str
    forme: str
    conditionnement: str
    unites: int | None
    prix: Decimal
    source: str


def norm(s: str) -> str:
    return " ".join(
        "".join(c for c in unicodedata.normalize("NFKD", s.casefold()) if not unicodedata.combining(c)).split()
    )


def strength(s: str) -> str:
    s = norm(s)
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(g|mg|µg|μg|mcg)", s)
    if m:
        amount = Decimal(m[1].replace(",", "."))
        factor = {
            "g": Decimal(1000),
            "mg": Decimal(1),
            "μg": Decimal(".001"),
            "µg": Decimal(".001"),
            "mcg": Decimal(".001"),
        }[m[2]]
        val = amount * factor
        return f"{val:f}".rstrip("0").rstrip(".") if val % 1 else str(int(val))
    return s


def ingredients(s: str) -> tuple[str, ...]:
    return tuple(sorted(norm(i) for i in s.split("|")))


def med_key(m: Medicine):
    return norm(m.nom), ingredients(m.molecule), strength(m.dosage), norm(m.forme), norm(m.conditionnement)


def build_catalog() -> list[Medicine]:
    items: list[Medicine] = []

    def add(n, dci, d, f, pack, p, url):
        units = pack if isinstance(pack, int) else None
        packaging = f"Boîte de {pack}" if units else pack
        items.append(Medicine(n, dci, d, f, packaging, units, Decimal(str(p)), url))

    def rows(dci, data, url):
        for n, d, f, b, p in data:
            add(n, dci, d, f, b, p, url)

    c = "Comprimé"
    sc = "Comprimé sécable"
    eff = "Comprimé effervescent"
    ec = "Comprimé effervescent sécable"
    pel = "Comprimé pelliculé"
    en = "Comprimé enrobé"
    oro = "Comprimé orodispersible"
    gel = "Gélule"
    sac = "Sachet"
    sup = "Suppositoire"
    sol = "Solution buvable"
    disp = "Comprimé dispersible"

    rows("Paracétamol", [
        ("Doliprane", "1000 mg", ec, 8, 13.70), ("Doliprane", "1000 mg", sc, 10, 13.10),
        ("Doliprane", "1000 mg", sup, 10, 13.40), ("Doliprane", "100 mg", sac, 12, 8.10),
        ("Doliprane", "100 mg", sup, 10, 8.10), ("Doliprane", "150 mg", sac, 12, 9.10),
        ("Doliprane", "150 mg", sup, 10, 9.10), ("Doliprane", "200 mg", sac, 12, 10.50),
        ("Doliprane", "200 mg", sup, 10, 11), ("Doliprane", "300 mg", sac, 12, 12),
        ("Doliprane", "300 mg", sup, 10, 12), ("Doliprane", "500 mg", eff, 16, 14.80),
        ("Doliprane", "500 mg", sc, 20, 9.60), ("Doliprane", "500 mg", gel, 16, 14.30),
        ("Doliprane", "500 mg", sac, 12, 13.40),
    ], D_LIST)
    rows("Paracétamol", [
        ("Andol", "1000 mg", eff, 8, 14.50), ("Andol", "1000 mg", sc, 8, 9.90),
        ("Andol", "500 mg", eff, 16, 14), ("Andol", "3 %", sol, "Flacon de 90 ml", 16.40),
        ("Cetamyl", "1000 mg", sc, 10, 12.30), ("Cetamyl", "1000 mg", eff, 8, 13.50),
        ("Cetamyl", "3 %", sol, "Flacon de 90 ml", 16), ("Cetamyl", "500 mg", eff, 20, 14.30),
        ("Cetamyl", "500 mg", sac, 12, 13.40), ("Claradol", "500 mg", eff, 16, 16),
        ("Doli Pediatrique", "3 %", sol, "Flacon de 90 ml", 16.40),
    ], PARA)
    add("Dolostop", "Paracétamol", "100 mg", sac, 24, 13.20, MMA + "dolostop-100mg-sachet/")
    add("Dolostop", "Paracétamol", "100 mg", sac, 12, 7.50, MMA + "dolostop-100mg-sachet-2/")
    add("Efferalgan", "Paracétamol", "500 mg", eff, 16, 14.90, MMA + "efferalgan-500-mg-comprime-effervescent/")
    for n, f, p, slug in [
        ("Brufen", en, 33, "brufen-400-mg-comprime-enrobe"),
        ("Dolifen", pel, 27.10, "dolifen-400-mg-comprime-pellicule"),
        ("No-Dol Fen", pel, 28, "no-dol-fen-400-mg-comprime-pellicule"),
        ("Nurodol", en, 28, "nuradol-400-mg-comprimes-enrobes"),
    ]:
        add(n, "Ibuprofène", "400 mg", f, 30, p, MMA + slug + "/")
    rows("Ibuprofène", [
        ("Intralgis", "200 mg", pel, 20, 21.20),
        ("Intralgis", "100 mg / 5 ml", "Suspension buvable", "Flacon de 150 ml", 20.60),
        ("No-Dol Fen", "20 mg / ml", "Suspension orale", "Flacon de 150 ml", 21),
        ("Ibuphil", "5 %", "Gel", "Tube de 50 g", 34.60),
    ], "https://medicament.ma/?choice=generique&s=4203")
    for n, f, b, p, slug in [
        ("Cetiral", pel, 15, 42.80, "cetiral-10-mg-comprime-pellicule"),
        ("Cezin", c, 7, 10.30, "cezin-10-mg-comprime-5"),
        ("Aler-Z", pel, 7, 21.50, "aler-z-10mg-comprime-pellicule"),
    ]:
        add(n, "Cétirizine", "10 mg", f, b, p, MMA + slug + "/")
    rows("Oméprazole", [
        ("Omegen", "10 mg", gel, 28, 47.80), ("Omegen", "10 mg", gel, 14, 24.70),
        ("Omegen", "10 mg", gel, 7, 14.10), ("Omegen", "20 mg", gel, 28, 66.30),
        ("Omegen", "20 mg", gel, 14, 35.50), ("Omegen", "20 mg", gel, 7, 24.30),
    ], O_LIST)
    add("Omepral", "Oméprazole", "20 mg", gel, 14, 49.30, MMA + "omepral-20-mg-gelule/")
    add("Prazol", "Oméprazole", "20 mg", gel, 28, 89.70, MMA + "prazol-20-mg-gelule-3/")
    add("Spasfon", "Phloroglucinol | Triméthylphloroglucinol", "80 mg (dosage affiché)", en, 30, 21.10, MMA + "spasfon-80-mg-comprime-enrobe/")
    add("Megasfon", "Phloroglucinol", "80 mg", oro, 10, 18.30, MMA + "megasfon-80-mg-80-mg-comprime-pellicule/")
    add("Megasfon", "Phloroglucinol", "80 mg", oro, 20, 32.10, MMA + "megasfon-80-mg80-mg-comprime-pellicule/")
    for n, b, p in [
        ("Amoxicilline SP", 12, 51.40), ("Amoxil", 12, 51.40), ("Biomox", 12, 51.40),
        ("Clamoxyl", 12, 51.40), ("Starmox", 12, 51.40), ("Aximycine", 14, 59.90),
        ("Dispamox", 14, 59.90), ("Neomox", 14, 59.90), ("Starmox", 16, 68.20),
        ("Aximycine", 24, 90.40), ("Biomox", 24, 90.40), ("Dispamox", 24, 90.40),
        ("Neomox", 24, 90.40), ("Amoxil", 24, 96.90),
    ]:
        add(n, "Amoxicilline", "1000 mg", disp, b, p, AMOX1)
    for n, b, p in [
        ("Amoxicilline SP", 12, 32.30), ("Amoxil", 12, 32.30), ("Clamoxyl", 12, 32.30),
        ("Dispamox", 12, 32.30), ("Neomox", 12, 32.30), ("Starmox", 12, 32.30),
        ("Aximycine", 16, 43.10), ("Starmox", 16, 43.10), ("Amoxicilline SP", 24, 56.90),
        ("Aximycine", 24, 56.90), ("Neomox", 24, 56.90), ("Amoxil", 24, 61.20),
    ]:
        add(n, "Amoxicilline", "500 mg", disp, b, p, AMOX5)
    return items


def parse_csv_rows(rows_iter, base_meds: list[Medicine]) -> list[Medicine]:
    result: dict = {}
    for i, r in enumerate(rows_iter, 2):
        try:
            p = Decimal(r["prix"].replace(",", "."))
            u = int(r["unites"]) if str(r["unites"]).strip() else None
            url = r["source"].strip()
            fields = [r[k].strip() for k in ("nom", "molecule", "dosage", "forme", "conditionnement")]
            if (
                not all(fields)
                or not p.is_finite()
                or p <= 0
                or (u is not None and u <= 0)
                or urlparse(url).scheme not in ("http", "https")
                or not urlparse(url).netloc
            ):
                raise ValueError("champs invalides")
            m = Medicine(*fields, u, p, url)
            result[med_key(m)] = m
        except (KeyError, AttributeError, ValueError, InvalidOperation) as e:
            raise ValueError(f"CSV, ligne {i}: {e}") from e
    merged = {med_key(m): m for m in base_meds}
    merged.update(result)
    return list(merged.values())


def load_csv(path: str, base_meds: list[Medicine]) -> list[Medicine]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return parse_csv_rows(csv.DictReader(f), base_meds)


def unit_price(m: Medicine) -> Decimal | None:
    if m.unites and norm(m.forme).startswith(("comprime", "gelule", "sachet", "suppositoire")):
        return m.prix / m.unites
    return None


def fmt_money(p: Decimal | None) -> str:
    return "—" if p is None else f"{p:.2f} DH"


def search_meds(meds: list[Medicine], query: str, molecule: str = "", forme: str = "") -> list[Medicine]:
    terms = norm(query).split()
    return [
        m
        for m in meds
        if all(t in norm(" ".join((m.nom, m.molecule, m.dosage, m.forme, m.conditionnement))) for t in terms)
        and (not molecule or m.molecule == molecule)
        and (not forme or m.forme == forme)
    ]


def alternatives(meds: list[Medicine], m: Medicine):
    same, other = [], []
    for a in meds:
        if med_key(a) == med_key(m) or ingredients(a.molecule) != ingredients(m.molecule):
            continue
        if strength(a.dosage) == strength(m.dosage) and norm(a.forme) == norm(m.forme):
            same.append(a)
        else:
            other.append(a)
    return (
        sorted(same, key=lambda a: (a.prix, a.nom)),
        sorted(other, key=lambda a: (a.nom, a.dosage, a.forme, a.prix)),
    )


def sort_meds(items: list[Medicine], order: str) -> list[Medicine]:
    if order == "price":
        return sorted(items, key=lambda m: (m.prix, m.nom))
    if order == "unit":
        return sorted(items, key=lambda m: (unit_price(m) is None, unit_price(m) or Decimal(0), m.nom))
    return sorted(items, key=lambda m: (norm(m.nom), m.dosage, m.forme, m.prix))


def csv_text(meds: list[Medicine]) -> str:
    s = StringIO()
    writer = csv.DictWriter(s, fieldnames=list(Medicine.__dataclass_fields__))
    writer.writeheader()
    writer.writerows(asdict(m) for m in meds)
    return s.getvalue()


def to_records(items: list[Medicine], ref: Medicine | None = None) -> list[dict]:
    out = []
    for m in items:
        up = unit_price(m)
        out.append({
            "Produit": f"{m.nom} (Même marque)" if ref and norm(m.nom) == norm(ref.nom) else m.nom,
            "Composition (DCI)": m.molecule,
            "Dosage": m.dosage,
            "Forme": m.forme,
            "Conditionnement": m.conditionnement,
            "PPV": fmt_money(m.prix),
            "Prix / unité": fmt_money(up),
            "Source": m.source,
        })
    return out


def get_cli_data_path() -> str | None:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--data", default=None)
    args, _ = parser.parse_known_args()
    return args.data


@st.cache_data
def get_base_meds(data_path: str | None) -> list[Medicine]:
    meds = build_catalog()
    return load_csv(data_path, meds) if data_path else meds


def main():
    st.set_page_config(page_title="SmartMed | Catalogue médicaments", page_icon="✚", layout="wide")
    st.title("✚ SmartMed 2.0")
    st.caption("Rechercher • Comparer • Consulter les prix au Maroc")

    meds = get_base_meds(get_cli_data_path())

    uploaded = st.file_uploader("Fusionner un fichier CSV supplémentaire (optionnel)", type=["csv"])
    if uploaded is not None:
        try:
            text = uploaded.getvalue().decode("utf-8-sig")
            meds = parse_csv_rows(csv.DictReader(StringIO(text)), meds)
            st.success("CSV fusionné avec succès.")
        except (UnicodeDecodeError, ValueError) as exc:
            st.error(f"Erreur CSV : {exc}")

    st.warning(
        "**Information, pas prescription.** Prix publiés à titre indicatif, non actualisés en temps réel ; "
        "disponibilité et prix à confirmer en pharmacie. Aucune substitution automatique. "
        "Les antibiotiques nécessitent un avis médical et une prescription lorsque requise."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Présentations", len(meds))
    c2.metric("Marques", len({norm(m.nom) for m in meds}))
    c3.metric("Compositions (DCI)", len({ingredients(m.molecule) for m in meds}))
    c4.metric("Devise", "DH")

    tab_search, tab_compare, tab_db = st.tabs(["⌕ Recherche", "⇄ Comparaison", "▤ Base de données"])

    with tab_search:
        col_q, col_mol, col_form, col_sort = st.columns([2, 1.2, 1.2, 1])
        q = col_q.text_input("Recherche", placeholder="Ex. Doliprane 500")
        mols = ["Toutes"] + sorted({m.molecule for m in meds})
        formes = ["Toutes"] + sorted({m.forme for m in meds})
        mol = col_mol.selectbox("Composition", mols)
        f = col_form.selectbox("Forme", formes)
        sort_labels = {"Nom": "name", "Prix de boîte": "price", "Prix par unité": "unit"}
        order = sort_labels[col_sort.selectbox("Trier par", list(sort_labels.keys()))]

        found = sort_meds(search_meds(meds, q, "" if mol == "Toutes" else mol, "" if f == "Toutes" else f), order)
        st.subheader(f"{len(found)} présentation(s)")
        if found:
            st.dataframe(
                to_records(found),
                use_container_width=True,
                hide_index=True,
                column_config={"Source": st.column_config.LinkColumn("Source", display_text="Fiche ↗")},
            )
        else:
            st.info("Aucune présentation trouvée dans cette base.")

        st.download_button(
            "Exporter CSV",
            data=csv_text(meds).encode("utf-8-sig"),
            file_name="smartmed_catalogue.csv",
            mime="text/csv",
        )

    with tab_compare:
        labels_map = {f"{m.nom} · {m.dosage} · {m.forme} · {m.conditionnement} (#{i})": i for i, m in enumerate(meds)}
        sorted_keys = sorted(labels_map.keys(), key=norm)
        selected_label = st.selectbox("Médicament de référence", sorted_keys)
        ref = meds[labels_map[selected_label]]

        st.info(
            f"**{ref.nom} · {ref.dosage}** — {ref.molecule} · {ref.forme} · {ref.conditionnement} | "
            f"**{fmt_money(ref.prix)}** · Prix/unité : {fmt_money(unit_price(ref))} · [Source du prix]({ref.source})"
        )

        same, other = alternatives(meds, ref)
        st.subheader(f"1. Même composition, même dosage et même forme ({len(same)})")
        st.caption("Correspondances selon les champs du catalogue, sans garantie de bioéquivalence. Tri par prix de boîte.")
        if same:
            st.dataframe(
                to_records(same, ref),
                use_container_width=True,
                hide_index=True,
                column_config={"Source": st.column_config.LinkColumn("Source", display_text="Fiche ↗")},
            )
        else:
            st.info("Aucune présentation trouvée dans cette base.")

        st.subheader(f"2. Autres dosages ou formes de la même composition ({len(other)})")
        st.warning(
            "Ces présentations ne sont pas des substituts directs. Ne changez jamais le dosage, la forme ou le traitement sans validation professionnelle."
        )
        if other:
            st.dataframe(
                to_records(other, ref),
                use_container_width=True,
                hide_index=True,
                column_config={"Source": st.column_config.LinkColumn("Source", display_text="Fiche ↗")},
            )
        else:
            st.info("Aucune présentation trouvée dans cette base.")

        partial = [
            a for a in meds
            if med_key(a) != med_key(ref)
            and ingredients(a.molecule) != ingredients(ref.molecule)
            and norm(a.nom) == norm(ref.nom)
        ]
        if partial:
            st.subheader("3. Même marque, composition différente")
            st.warning("Produits distincts, non interchangeables.")
            st.dataframe(
                to_records(partial, ref),
                use_container_width=True,
                hide_index=True,
                column_config={"Source": st.column_config.LinkColumn("Source", display_text="Fiche ↗")},
            )

    with tab_db:
        st.subheader("Base de données")
        st.caption("Catalogue extensible de présentations et prix publics de vente publiés.")
        st.dataframe(
            to_records(meds),
            use_container_width=True,
            hide_index=True,
            column_config={"Source": st.column_config.LinkColumn("Source", display_text="Fiche ↗")},
        )

    st.divider()
    st.caption(
        "Sources : fiches individuelles ou listes de Medicament.ma et Generique.ma "
        "(consultées le 01/12/2026, données de dates variables). "
        "Prix par unité = prix de boîte / nombre d’unités, jamais une recommandation de dose."
    )


if __name__ == "__main__":
    main()
