"""Belts, techniques, glossary: contenuto, filtri, 404 e no risposte quiz esposte."""
from .conftest import API, assert_error, register_user


def test_belts_seven_in_order(client):
    resp = client.get(f"{API}/belts")
    assert resp.status_code == 200
    belts = resp.json()
    assert len(belts) == 7
    assert [b["id"] for b in belts] == ["6kyu", "5kyu", "4kyu", "3kyu", "2kyu", "1kyu", "shodan"]
    for b in belts:
        assert set(b) == {"id", "name", "color", "description", "hex"}
        assert b["hex"].startswith("#")


def test_techniques_fourteen_across_categories(client):
    techs = client.get(f"{API}/techniques").json()
    assert len(techs) == 14
    cats = {t["category"] for t in techs}
    assert cats == {"immobilizzazione", "proiezione", "armi", "ukemi"}
    for t in techs:
        assert {"id", "name", "kanji", "category", "subtitle", "belt_levels"} <= set(t)


def test_technique_filters(client):
    immobilizzazioni = client.get(f"{API}/techniques", params={"category": "immobilizzazione"}).json()
    assert len(immobilizzazioni) == 5
    shodan = client.get(f"{API}/techniques", params={"belt_level": "shodan"}).json()
    assert shodan and all("shodan" in t["belt_levels"] for t in shodan)
    combo = client.get(f"{API}/techniques", params={"category": "armi", "belt_level": "shodan"}).json()
    assert {t["id"] for t in combo} <= {t["id"] for t in shodan}
    assert all(t["category"] == "armi" for t in combo)


def test_technique_invalid_filters_validation(client):
    err = assert_error(client.get(f"{API}/techniques", params={"category": "cartone"}), 422, "VALIDATION_ERROR")
    assert ("query", "category") in [tuple(f["loc"]) for f in err["fields"]]
    assert_error(client.get(f"{API}/techniques", params={"belt_level": "9kyu"}), 422, "VALIDATION_ERROR")


def test_technique_detail_and_404(client):
    resp = client.get(f"{API}/techniques/shihonage")
    body = resp.json()
    assert resp.status_code == 200
    assert set(body) == {"id", "name", "kanji", "category", "subtitle", "description",
                         "belt_levels", "steps", "tip"}
    assert len(body["steps"]) >= 4
    missing = client.get(f"{API}/techniques/non-esiste")
    assert_error(missing, 404, "NOT_FOUND")


def test_technique_summaries_hide_steps(client):
    t = client.get(f"{API}/techniques").json()[0]
    assert "steps" not in t and "tip" not in t


def test_glossary_min_28_and_search(client):
    terms = client.get(f"{API}/glossary").json()
    assert len(terms) >= 28
    for term in terms:
        assert set(term) == {"id", "term", "kanji", "pronunciation", "translation", "category"}
    hits = client.get(f"{API}/glossary", params={"search": "armonia"}).json()
    assert any(t["id"] == "aikido" for t in hits)
    # case-insensitive sul termine
    hits2 = client.get(f"{API}/glossary", params={"search": "HAKAMA"}).json()
    assert [t["id"] for t in hits2] == ["hakama"]
    # ricerca per categoria
    assert client.get(f"{API}/glossary", params={"search": "armi"}).json()
    assert client.get(f"{API}/glossary", params={"search": "voceinesistentexyz"}).json() == []


def test_quizzes_list_without_answers(client):
    quizzes = client.get(f"{API}/quizzes").json()
    assert len(quizzes) == 3
    counts = {q["id"]: q["question_count"] for q in quizzes}
    assert sorted(counts.values()) == [4, 5, 5]
    for q in quizzes:
        assert set(q) == {"id", "title", "level", "description", "question_count"}


def test_quiz_detail_never_exposes_correct_answers(client):
    resp = client.get(f"{API}/quizzes/quiz-fondamenti")
    body = resp.json()
    assert resp.status_code == 200
    assert len(body["questions"]) == 5
    for q in body["questions"]:
        assert set(q) == {"id", "prompt", "options"}
        assert len(q["options"]) == 4
        for o in q["options"]:
            assert set(o) == {"id", "text"}
    raw = resp.text.lower()
    assert "is_correct" not in raw
    assert "correct_option" not in raw
    assert "explanation" not in raw


def test_quiz_detail_404(client):
    assert_error(client.get(f"{API}/quizzes/quiz-fantasma"), 404, "NOT_FOUND")


# ---------------------------------------------------------------------------
# Revisione contenuti (collaudo 2026-12-09): categorie corrette e typo rimosso
# ---------------------------------------------------------------------------

EXPECTED_CATEGORIES = {
    "ikkyo": "immobilizzazione",
    "nikyo": "immobilizzazione",
    "sankyo": "immobilizzazione",
    "yonkyo": "immobilizzazione",
    "udegarami": "immobilizzazione",
    "kotegaeshi": "proiezione",
    "shihonage": "proiezione",
    "kaitenage": "proiezione",
    "iriminage": "proiezione",
    "aiki-ken": "armi",
    "aiki-jo": "armi",
    "jodori": "armi",
    "mae-ukemi": "ukemi",
    "yoko-ukemi": "ukemi",
}


def test_technique_categories_after_review(client):
    techs = client.get(f"{API}/techniques").json()
    assert {t["id"]: t["category"] for t in techs} == EXPECTED_CATEGORIES
    # verifica puntuale sui due scambi segnalati, anche nel dettaglio
    assert client.get(f"{API}/techniques/kotegaeshi").json()["category"] == "proiezione"
    assert client.get(f"{API}/techniques/udegarami").json()["category"] == "immobilizzazione"
    # conteggi per categoria invariati: 5 immobilizzazioni, 4 proiezioni
    assert len(client.get(f"{API}/techniques", params={"category": "immobilizzazione"}).json()) == 5
    assert len(client.get(f"{API}/techniques", params={"category": "proiezione"}).json()) == 4


def test_yonkyo_subtitle_no_meridian_typo(client):
    yonkyo = client.get(f"{API}/techniques/yonkyo").json()
    assert "meridian" not in str(yonkyo).lower()
    assert yonkyo["subtitle"] == "Quarta lezione: pressione sul nervo radiale dell'avambraccio"


def test_no_meridian_term_anywhere_in_catalog(client):
    import json

    blob = json.dumps(client.get(f"{API}/techniques").json()).lower()
    for tid in EXPECTED_CATEGORIES:
        blob += json.dumps(client.get(f"{API}/techniques/{tid}").json()).lower()
    assert "meridian" not in blob


# ---------------------------------------------------------------------------
# Watchlist refusi (revisione editoriale 2026-12-09)
# ---------------------------------------------------------------------------

TYPO_WATCHLIST = [
    "meridian",            # yonkyo, sottotitolo
    "proiettatolo",        # shihonage, descrizione
    "percosiv",            # quiz fondamenti, distrattore q-f5
    "posura",              # glossario kamae
    "illuminazione",       # glossario dojo
    "lato d'ingresso",     # glossario kamiza
    "san-sèi",             # pronuncia sensei
    "sci-len-tai",         # pronuncia shizentai
    "kanwase",             # termine inesistente (jo-dori)
    "uchicon",             # refuso per uchikomi (aiki-jo)
    "police sotto",        # frammisto francese (yonkyo)
]


def _catalog_blob(client) -> str:
    import json

    parts = [
        json.dumps(client.get(f"{API}/techniques").json()),
        json.dumps(client.get(f"{API}/glossary").json()),
        json.dumps(client.get(f"{API}/quizzes").json()),
    ]
    parts += [json.dumps(client.get(f"{API}/techniques/{tid}").json()) for tid in EXPECTED_CATEGORIES]
    parts += [json.dumps(client.get(f"{API}/quizzes/{qid}").json())
              for qid in ("quiz-fondamenti", "quiz-tecniche", "quiz-glossario")]
    return json.dumps(parts).lower()


def test_no_known_typos_served_by_api(client):
    blob = _catalog_blob(client)
    for bad in TYPO_WATCHLIST:
        assert bad not in blob, f"refuso servito via API: {bad!r}"


def test_editorial_corrections_applied(client):
    # Shihon-nage: descrizione corretta
    shihonage = client.get(f"{API}/techniques/shihonage").json()
    assert "proiettandolo alle proprie spalle" in shihonage["description"]
    # Yonkyo: sottotitolo senza typo, formulazione prudente
    yonkyo = client.get(f"{API}/techniques/yonkyo").json()
    assert yonkyo["subtitle"] == "Quarta lezione: pressione sul nervo radiale dell'avambraccio"
    # Glossario: correzioni puntuali
    terms = {t["id"]: t for t in client.get(f"{API}/glossary").json()}
    assert terms["dojo"]["translation"] == "Luogo della Via: la sala di allenamento con il tatami."
    assert terms["kamae"]["translation"].startswith("Postura d'attesa")
    assert terms["sensei"]["pronunciation"] == "sen-sèi"
    assert terms["shizentai"]["pronunciation"] == "sci-zen-tai"
    assert terms["kamiza"]["translation"] == "Parete d'onore del dojo, verso cui si rivolge il saluto."
    # Quiz fondamenti: distrattore q-f5 riscritto in italiano naturale
    quiz = client.get(f"{API}/quizzes/quiz-fondamenti").json()
    q5 = next(q for q in quiz["questions"] if q["id"] == "q-f5")
    texts = [o["text"] for o in q5["options"]]
    assert "L'uso esclusivo di percussioni" in texts
