# Aikido App — Checklist di collaudo fase 1

Questa checklist va completata sulla nuova applicazione locale, con dati fittizi creati appositamente. Non usa credenziali o dati dell'app Emergent.

## Avvio pulito

- [ ] Installazione backend da dipendenze versionate riuscita.
- [ ] Migrazione Alembic e seed eseguibili due volte senza duplicati.
- [ ] Installazione frontend e build TypeScript riuscite.
- [ ] Backend e frontend avviabili con i comandi documentati.
- [ ] Database locale, `.env`, venv e `node_modules` esclusi da Git.

## Autenticazione e profilo

- [ ] Registrazione valida e accesso automatico.
- [ ] Nome/email/password non validi mostrano errori italiani associati ai campi, senza crash.
- [ ] Email duplicata gestita con `409` e messaggio comprensibile.
- [ ] Login errato mostra un messaggio generico, senza rivelare quale dato è errato.
- [ ] Ricaricamento pagina conserva la sessione tramite cookie.
- [ ] Cookie HttpOnly/SameSite verificato; nessun token auth in localStorage.
- [ ] Logout invalida la sessione lato server e protegge nuovamente `/app`.
- [ ] Modifica nome e cintura persistente dopo ricaricamento.

## Tecniche e glossario

- [ ] 14 tecniche e 7 gradi caricati dal backend.
- [ ] Filtri per categoria/grado corretti e combinabili secondo il contratto.
- [ ] Dettaglio tecnica completo; ID inesistente gestito senza crash.
- [ ] Almeno 28 termini; ricerca su termine/traduzione/categoria e stato vuoto.
- [ ] Navigazione completa da tastiera e stato selezionato annunciato.

## Diario

- [ ] Creazione con dati validi e tecniche multiple.
- [ ] Durata 0/negativa/eccessiva, data non valida e note oltre limite rifiutati.
- [ ] Modifica di durata, sensazione, tecniche e note.
- [ ] Cancellazione con conferma UI e aggiornamento lista/statistiche.
- [ ] Un secondo utente non può leggere, modificare o cancellare il record del primo tramite ID diretto.
- [ ] Contenuti simili a HTML/Script nelle note visualizzati come testo, non eseguiti.

## Quiz e statistiche

- [ ] Il dettaglio scaricato non contiene risposte corrette o spiegazioni.
- [ ] È obbligatoria una risposta per ogni domanda.
- [ ] Payload incompleti, duplicati o con ID estranei rifiutati dal backend.
- [ ] Invio valido calcolato sul server e tentativo persistente.
- [ ] Risultato con punteggio e correzioni coerenti.
- [ ] Dashboard aggiorna numero quiz e risultati recenti.
- [ ] Sessioni e minuti della dashboard coincidono con il diario dopo ogni CRUD.
- [ ] Le statistiche di un utente non includono dati di altri utenti.

## Errori e robustezza

- [ ] Tutte le risposte FastAPI/Pydantic seguono il formato `error` concordato.
- [ ] `401`, `403`, `404`, `409`, `422` e `500` non mostrano mai oggetti grezzi in React.
- [ ] Backend irraggiungibile: messaggio controllato e possibilità di riprovare.
- [ ] Doppio click su submit non genera operazioni duplicate.
- [ ] Nessun errore React o eccezione non gestita nella console dei flussi principali.

## Responsive, design e accessibilità

- [ ] Controlli a 390 × 844, 768 px e desktop largo senza overflow orizzontale.
- [ ] Bottom nav mobile non copre contenuti o pulsanti finali.
- [ ] Navigazione desktop distinta e tutte le route raggiungibili.
- [ ] Un solo H1 per vista, title aggiornato, `lang=it`, landmark corretti.
- [ ] Label, autocomplete, focus visibile, annuncio errori e target touch verificati.
- [ ] Radio/`aria-pressed` coerenti per ogni selezione.
- [ ] `prefers-reduced-motion` rispettato.
- [ ] Font locali, nessuna richiesta a CDN o immagini remote.

## Build e pubblicazione futura

- [ ] Test backend, frontend e build di produzione tutti verdi.
- [ ] Source map di produzione disabilitati.
- [ ] Lighthouse sulla build di produzione misurato e risultati registrati senza confonderli con la preview dev.
- [ ] README con setup, comandi, struttura, limiti e roadmap fase 2.
- [ ] Nessun segreto, database reale, credenziale Emergent o file temporaneo nella cronologia Git.
- [ ] Scelta consapevole se includere nell'eventuale repository pubblico gli audit della vecchia anteprima.
- [ ] Pubblicazione GitHub soltanto dopo esplicita conferma dell'utente.
