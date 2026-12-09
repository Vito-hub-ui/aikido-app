# Aikido App — Architettura e piano di sviluppo

## Decisioni approvate

- Ricostruzione da zero, senza importare il codice Emergent.
- Sviluppo interamente locale fino al completamento.
- Fase 1: autenticazione, dashboard, tecniche, glossario, diario, quiz e profilo di base.
- Fase 2: Sensei AI e profilo avanzato. Nessuna chiamata AI nella fase 1.
- Direzione visiva: stile dojo evoluto, non copia pixel-per-pixel dell'anteprima.
- Repository Git locale; pubblicazione GitHub soltanto dopo conferma esplicita finale.

## Stack

- **Frontend:** React, TypeScript, Vite, React Router, TanStack Query, CSS custom con variabili, Lucide React. Font autonomi tramite pacchetti `@fontsource`, senza richieste a Google Fonts o CDN.
- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, Alembic, Pydantic, SQLite.
- **Test:** pytest/TestClient per backend; Vitest e Testing Library per frontend; test end-to-end dopo l'integrazione.

## Struttura

```text
aikido-app/
├── frontend/          # applicazione React, di competenza del task frontend
├── backend/           # API, database e test, di competenza del task backend
├── docs/              # architettura e contratti condivisi
├── AUDIT_INIZIALE_2026-12-09.md
├── VERIFICA_FUNZIONI_INTERNE_2026-12-09.md
└── README.md
```

## Autenticazione e sicurezza

- Sessioni opache casuali, salvate nel database solo come hash SHA-256.
- Cookie `aikodo_session` con `HttpOnly`, `SameSite=Lax`, percorso limitato e `Secure` configurabile per produzione.
- Nessun token di autenticazione in `localStorage`.
- Scadenza e revoca della sessione; logout che invalida il record lato server.
- Password con hash moderno tramite `pwdlib`/Argon2, mai in chiaro o nei log.
- Validazione backend di tutti gli input e controlli di proprietà su ogni risorsa utente.
- CORS con allowlist locale; Vite proxy verso `/api` in sviluppo.
- Per richieste che modificano dati, verifica dell'origine o difesa CSRF equivalente, coerente con l'uso dei cookie.
- Errori API normalizzati secondo `API_FASE_1.md`: mai rendere oggetti grezzi in React.
- Nessun segreto reale versionato; solo `.env.example` con valori fittizi.

## Modello funzionale

### Utenti e profilo

Registrazione, login, logout, recupero utente corrente, modifica nome e cintura. Gradi previsti: `6kyu`, `5kyu`, `4kyu`, `3kyu`, `2kyu`, `1kyu`, `shodan`.

### Tecniche

Catalogo pubblico con categorie `immobilizzazione`, `proiezione`, `armi`, `ukemi`; filtri per categoria e grado; dettaglio con kanji, pronuncia/nome, descrizione, passaggi, consiglio e gradi. Contenuti iniziali originali in italiano, facilmente modificabili tramite seed.

### Glossario

Termini con kanji, pronuncia, traduzione e categoria. Ricerca su termine, traduzione e categoria, con stato vuoto esplicito.

### Diario

CRUD completo delle sole sessioni dell'utente autenticato: data, durata, sensazione (`energico`, `buono`, `stanco`, `concentrato`), tecniche praticate e note. Le statistiche devono riflettere creazione, modifica e cancellazione.

### Quiz

Elenco e dettaglio senza risposte corrette esposte. Invio completo all'utente autenticato, validazione delle risposte, valutazione lato server, persistenza del tentativo e restituzione di punteggio/correzioni. Dashboard con numero tentativi e risultati recenti.

### Sensei — soltanto predisposizione futura

Nessuna route che chiami provider esterni nella fase 1. Si può mostrare una card informativa “Disponibile nella fase successiva”, senza simulare risposte AI.

## UX e accessibilità

- Landing pubblica, registrazione/accesso e area `/app` protetta.
- Navigazione desktop distinta da quella mobile; bottom navigation su piccoli schermi.
- Palette inchiostro/avorio/rosso dojo, Cormorant Garamond + Manrope locali, decorazioni CSS/SVG originali e leggere.
- Un solo H1 per vista, landmark corretti, `lang="it"`, title aggiornato per route.
- Label associate, focus visibile, errori annunciati, target touch adeguati.
- Stato selezionato con radio group oppure `aria-pressed`, secondo il controllo.
- Animazioni leggere e disattivabili con `prefers-reduced-motion`.
- Nessuna immagine remota pesante o dipendenza da Unsplash/Pexels.

## Fasi

1. **Fondamenta e funzioni core:** backend, frontend, seed, autenticazione e funzioni sopra elencate.
2. **Integrazione e qualità:** test E2E, controlli mobile/desktop, accessibilità, gestione errori, build produzione e documentazione.
3. **Fase successiva separata:** Sensei AI configurabile e profilo avanzato.
4. **Rilascio:** build finale e pubblicazione GitHub solo dopo revisione e conferma esplicita dell'utente.
