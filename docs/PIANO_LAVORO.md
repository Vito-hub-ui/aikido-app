# Piano di lavoro Aikido App

## Completato

- Audit dell'app Emergent e definizione dei miglioramenti.
- Ricostruzione da zero in locale con React/TypeScript/Vite e FastAPI/SQLite.
- Autenticazione, dashboard, tecniche, glossario, CRUD diario, quiz e profilo base.
- Migrazione Alembic e seed corretto: 7 cinture, 14 tecniche, 40 termini, 3 quiz.
- Sessioni sicure in cookie, validazione ed errori normalizzati, ownership delle risorse.
- Collaudo browser dei flussi principali, inclusi 401/409/422, logout e statistiche.
- Correzione logout, plurali, validazione email, contenuti seed e accessibilità dei controlli.
- Font locali, code-splitting e build di produzione senza source map.
- Verifica finale: 79 test backend e 31 frontend superati.
- Lighthouse landing: Performance 98, Accessibilità 100, SEO 100.
- Database di collaudo eliminato e seed finale pulito.

## Fase successiva separata

- Sensei AI con modalità/provider da scegliere e Markdown sicuro.
- Profilo avanzato ed eventuale rate limiting.
- Suite E2E Playwright automatizzata.
- Strategia di deployment e database per produzione.

## Git e pubblicazione

- Repository Git locale inizializzato su `main`.
- Configurare nome/email dell'autore prima del primo commit.
- Decidere se includere audit storici e report nel repository pubblico.
- Pubblicazione GitHub soltanto dopo revisione ed esplicita conferma dell'utente.

Documento conclusivo: [CONSEGNA_FASE_1.md](./CONSEGNA_FASE_1.md).
