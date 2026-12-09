# Aikido App — Contratto API fase 1

Tutte le route applicative hanno prefisso `/api/v1`. JSON UTF-8, date `YYYY-MM-DD`, timestamp ISO 8601. ID tecnici delle entità di catalogo: slug stringa. ID utenti e record transazionali: UUID stringa.

## Formato errori obbligatorio

Tutte le risposte di errore, inclusi errori di validazione FastAPI e richieste malformate, devono usare:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Controlla i dati inseriti.",
    "fields": [
      {"loc": ["body", "email"], "message": "Inserisci un indirizzo email valido."}
    ]
  }
}
```

`fields` può essere assente o vuoto. Codici minimi: `VALIDATION_ERROR`, `UNAUTHORIZED`, `FORBIDDEN`, `NOT_FOUND`, `CONFLICT`, `RATE_LIMITED` se implementato, `INTERNAL_ERROR`. Il frontend deve normalizzare anche errori di rete o risposte inattese senza mai renderizzare oggetti grezzi.

## Autenticazione

Cookie di sessione `aikodo_session`, HttpOnly, SameSite=Lax. Registrazione e login creano la sessione; logout la revoca. Le risposte non restituiscono token nel body.

### `POST /auth/register`

Body:

```json
{"name":"Nome","email":"nome@example.it","password":"password123","belt_level":"6kyu"}
```

Password 8–128 caratteri, nome 2–80, email normalizzata. `belt_level` opzionale, default `6kyu`. Risposta `201` con `User`; email duplicata → `409 CONFLICT`.

### `POST /auth/login`

Body `{email,password}`. Risposta `200 User`; credenziali errate → `401` con messaggio generico.

### `POST /auth/logout`

Autenticata. Risposta `204` e cookie rimosso. Anche sessione scaduta/assente può concludersi senza errore per rendere il logout idempotente.

### `GET /auth/me`

Autenticata. Risposta `200 User`; assenza/sessione non valida → `401`.

### `PATCH /users/me`

Autenticata. Body parziale `{name?,belt_level?}`, almeno un campo. Risposta `200 User`.

### Schema `User`

```json
{"id":"uuid","name":"Nome","email":"nome@example.it","belt_level":"6kyu","created_at":"ISO"}
```

## Cataloghi

### `GET /belts`

Risposta `200 Belt[]`, ordinati dal `6kyu` a `shodan`:

```json
[{"id":"6kyu","name":"6° Kyu","color":"Bianca","description":"...","hex":"#F4F1EA"}]
```

### `GET /techniques`

Pubblica. Query opzionali `category` e `belt_level`, entrambe validate. Risposta `200 TechniqueSummary[]`.

### `GET /techniques/{technique_id}`

Pubblica. Risposta `200 Technique`; ID assente → `404`.

```json
{
  "id":"shihonage",
  "name":"Shiho-nage",
  "kanji":"四方投げ",
  "category":"proiezione",
  "subtitle":"Proiezione nelle quattro direzioni",
  "description":"...",
  "steps":["..."],
  "tip":"...",
  "belt_levels":["5kyu","4kyu"]
}
```

`TechniqueSummary` contiene tutti i campi necessari alle card; può omettere `steps` e `tip`.

### `GET /glossary?search=testo`

Pubblica. Ricerca case-insensitive opzionale su termine, traduzione e categoria. Risposta `200 GlossaryTerm[]`:

```json
[{"id":"aikido","term":"Aikido","kanji":"合気道","pronunciation":"ah-ee-kee-doh","translation":"...","category":"filosofia"}]
```

## Quiz

### `GET /quizzes`

Risposta `200` con `[{id,title,level,description,question_count}]`.

### `GET /quizzes/{quiz_id}`

Risposta `200` con `{id,title,level,description,questions}`. Ogni domanda contiene `{id,prompt,options:[{id,text}]}`; **mai** risposte corrette o spiegazioni prima dell'invio.

### `POST /quizzes/{quiz_id}/attempts` — autenticata

Body:

```json
{"answers":[{"question_id":"q1","option_id":"a"}]}
```

Deve rispondere a ogni domanda esattamente una volta; rifiutare ID estranei al quiz, duplicati, risposte mancanti o extra con `VALIDATION_ERROR`. Risposta `201 AttemptResult`:

```json
{
  "id":"uuid",
  "quiz_id":"quiz-basics",
  "score":80,
  "correct":4,
  "total":5,
  "answers":[{"question_id":"q1","selected_option_id":"a","correct_option_id":"b","is_correct":false,"explanation":"..."}],
  "created_at":"ISO"
}
```

Il punteggio è arrotondato all'intero. Il tentativo appartiene all'utente corrente.

## Diario

Tutte le route richiedono autenticazione e filtro/verifica `user_id`. Un record di altro utente deve risultare non disponibile (`404`, senza rivelarne l'esistenza).

### `GET /journal`

Risposta `200 JournalEntry[]`, data decrescente e creazione decrescente.

### `POST /journal`

Body `JournalEntryInput`; risposta `201 JournalEntry`.

### `PATCH /journal/{entry_id}`

Body parziale con almeno un campo; risposta `200 JournalEntry`.

### `DELETE /journal/{entry_id}`

Risposta `204`.

### Schemi

```json
{
  "date":"2026-12-09",
  "duration_minutes":60,
  "feeling":"buono",
  "technique_ids":["ikkyo","shihonage"],
  "notes":"Appunti facoltativi"
}
```

Vincoli: durata 1–1440, note max 5000, massimo 20 tecniche, ID validi e senza duplicati. `JournalEntry` aggiunge `id`, `created_at`, `updated_at`.

## Statistiche

### `GET /stats` — autenticata

```json
{
  "sessions":3,
  "total_minutes":180,
  "quizzes_taken":2,
  "recent_quizzes":[{"id":"uuid","quiz_id":"quiz-basics","score":80,"correct":4,"total":5,"created_at":"ISO"}]
}
```

Solo dati dell'utente corrente, massimo 5 quiz recenti.

## Salute

`GET /api/v1/health` → `200 {"status":"ok","app":"Aikido App"}`.

## Seed minimo

- 7 gradi;
- 14 tecniche distribuite sulle quattro categorie;
- almeno 28 termini;
- 3 quiz, rispettivamente da 5, 5 e 4 domande;
- nessun utente reale o credenziale condivisa. Comando separato e idempotente per creare facoltativamente un account demo locale documentato solo nel README locale.
