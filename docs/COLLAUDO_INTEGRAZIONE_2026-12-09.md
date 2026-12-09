# Aikido App — Collaudo di integrazione locale

**Data:** 2026-12-09  
**Ambito:** nuova applicazione locale, non l'anteprima Emergent.

## Verifiche automatiche ripetute dall'orchestratore

- Backend: **69 test superati**, 3 warning non bloccanti.
- Frontend: **27 test superati** in 4 file.
- Build frontend: TypeScript e Vite completati; nessun file `.map` prodotto.
- Database SQLite, venv, dipendenze e build correttamente ignorati da Git.

## Flussi verificati nel browser reale

- Landing con `lang=it`, title dedicato e layout senza overflow.
- Registrazione con risposta `201`, accesso alla dashboard e nessuna chiave in `localStorage`.
- Diario: creazione `201`, modifica `200`, cancellazione `204`; lista e messaggi di conferma corretti.
- Note contenenti `<strong>Nota di test</strong>` mostrate letteralmente, senza elemento HTML iniettato.
- Statistiche: dopo creazione/modifica **1 sessione e 1 h 15 min**; dopo cancellazione **0 sessioni e 0 min**.
- Quiz `quiz-fondamenti`: 5 domande, invio `201`, risultato **60% (3/5)**, correzioni e tentativo recente in dashboard.
- Profilo: aggiornamento `200` di nome e cintura con UI aggiornata immediatamente.
- Mobile 390 × 844 px: dashboard, tecniche, diario e quiz senza overflow orizzontale; bottom navigation visibile.
- Un'interruzione deliberata/indotta dal timeout dei server è stata mostrata dal frontend come errore di rete controllato, senza crash React.

## Problemi emersi e correzioni avviate

1. **Logout bloccato:** il backend risponde `204`, ma il frontend resta su “Chiusura della sessione…”. È stata richiesta una correzione esplicita dello stato utente in cache e un test di regressione.
2. **Validazione email troppo permissiva:** `test@example.invalid` è stato accettato. È stata richiesta validazione con email-validator, senza DNS, e test dedicati.
3. **Plurali dashboard:** “1 Sessioni/1 Quiz completati” da correggere.
4. **Font:** la prima build includeva tutti i subset dei due font; è stata richiesta la limitazione al subset latin necessario.

## Ancora da ripetere/completare dopo le patch

- Logout, redirect da `/app` a `/accesso`, nuovo login e revoca sessione.
- Risposta `422` reale dal backend gestita nel form senza crash.
- Email duplicata `409` gestita nel form.
- Registrazione con dominio `.invalid` rifiutata.
- Navigazione browser di tecniche/filtri/dettaglio e glossario/ricerca sulla nuova integrazione.
- Nuova esecuzione completa di test backend/frontend e build ottimizzata.
- Pulizia del database di collaudo prima della consegna locale.
- E2E automatizzato e misurazione Lighthouse della build di produzione.

## Nota sui server

I primi server sono stati arrestati automaticamente dal limite di 120 secondi del tool; il successivo avvio usa un limite di un'ora. Verranno comunque fermati al termine del collaudo.

## Esito finale

Tutti i punti della sezione “Problemi emersi” sono stati corretti e riverificati. Logout, route protetta, 422, 401, 409 e login valido sono stati confermati nel browser. Anche tecniche, glossario e navigazione lazy sono stati completati. Il seed è stato corretto e il database rigenerato.

Verifica finale: 79 test backend e 31 frontend superati; build senza source map. Lighthouse dopo code-splitting: Performance 98, Accessibilità 100, SEO 100, TBT 180 ms, LCP 0,8 s, CLS 0. Vedi [CONSEGNA_FASE_1.md](./CONSEGNA_FASE_1.md).
