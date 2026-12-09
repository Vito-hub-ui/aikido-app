# Aikodo — Verifica delle funzioni interne

**Data:** 2026-12-09  
**Ambito:** ricognizione con account di test, prevalentemente in sola lettura.  
**Documento correlato:** [AUDIT_INIZIALE_2026-12-09.md](./AUDIT_INIZIALE_2026-12-09.md)

## Condizioni dei test

L'accesso con l'account di test fornito dall'utente è riuscito. Le credenziali non sono state salvate in questo documento o nel registro dei lavori.

Non sono state create sessioni di diario, inviate nuove domande al Sensei AI, completati quiz, modificati gradi di cintura o cancellati dati. Il quiz è stato annullato prima dell'invio finale e il modulo del diario è stato chiuso con “Annulla”.

## Funzionalità verificate

| Area | Esito della ricognizione |
|---|---|
| Login e dashboard | Accesso riuscito; statistiche, cintura, progressione e collegamenti alle sezioni caricati correttamente. |
| Libreria tecniche | 14 tecniche caricate. Il filtro “Proiezioni” mostra correttamente 5 elementi. |
| Dettaglio tecnica | `Shiho-nage` mostra kanji, categoria, descrizione, tre passaggi, consiglio e gradi associati. |
| Glossario | 28 termini caricati. La ricerca `zanshin` riduce la lista al solo termine corretto; una ricerca senza risultati mostra “Nessun termine trovato”. |
| Diario | Risposta API positiva e stato vuoto coerente. Il modulo “Nuova sessione” si apre con data, durata, sensazione, tecniche e note; chiusura senza salvataggio verificata. |
| Sensei AI | La cronologia esistente viene recuperata e mostrata. Nessuna nuova richiesta AI inviata. È stato però confermato un difetto di formattazione, descritto sotto. |
| Quiz | Il quiz `quiz-basics` carica la prima di 5 domande. Selezionare una risposta abilita “Avanti”; il quiz è stato annullato prima della conclusione. |
| Profilo | Nome, email dell'account di test e 7 opzioni di grado sono visualizzati. Nessuna modifica della cintura effettuata. |

## 1. Bug confermato — Markdown grezzo nelle risposte del Sensei AI

La cronologia contiene una risposta su Ikkyo nella quale il markup viene mostrato letteralmente, per esempio:

```text
**Due forme:**
## Importanza:
```

Anche i grassetti e alcuni elenchi appaiono con gli asterischi invece di essere formattati. Il contenuto testuale è leggibile, ma la presentazione è confusa e non coerente con la qualità visiva delle altre pagine.

### Correzione proposta

- Rendere il Markdown con un componente dedicato, per esempio `react-markdown` con i plugin effettivamente necessari.
- Non inserire la risposta con `dangerouslySetInnerHTML` senza sanitizzazione.
- Disabilitare o filtrare HTML grezzo e link pericolosi; applicare una allowlist se si usa un sanitizzatore.
- Definire stili per titoli, grassetti, elenchi, citazioni, codice e collegamenti.
- Aggiungere test con Markdown valido, HTML potenzialmente pericoloso e testo semplice.

## 2. Richieste API duplicate nell'anteprima di sviluppo

Durante la navigazione sono state osservate coppie di richieste identiche per:

- `/api/stats`, `/api/belts` e `/api/quizzes` nella dashboard;
- `/api/techniques` nella libreria e nel diario;
- `/api/journal` nel diario;
- `/api/tutor/history` nel Sensei;
- `/api/quizzes/quiz-basics` nel dettaglio quiz.

Il glossario, in confronto, è stato richiesto una sola volta. Il comportamento potrebbe dipendere da `React.StrictMode` e dalla doppia esecuzione degli effetti in sviluppo, quindi **non viene classificato come bug di produzione senza la verifica del codice**. Dai sorgenti occorre controllare effetti, chiavi React Query e configurazione dei refetch, quindi ripetere il test sulla build di produzione.

## 3. Stato selezionato non esposto semanticamente in alcuni controlli

Nei filtri delle tecniche e nelle risposte del quiz, i pulsanti selezionati non espongono `aria-pressed`; lo stesso controllo va esteso a sensazione del diario e gradi del profilo. La selezione è soprattutto visiva.

Interventi proposti:

- per una scelta singola come le risposte del quiz, valutare un gruppo di radio con `fieldset` e `legend`;
- per pulsanti di attivazione indipendenti o multipli, usare `aria-pressed` e una gestione coerente da tastiera;
- mantenere il feedback visivo già presente, aggiungendo quello semantico per screen reader;
- associare anche nel diario le etichette visive agli input, come già segnalato per login e registrazione.

## 4. Mobile e impaginazione

Con viewport **390 × 844 px**, dashboard, libreria tecniche e diario non presentano overflow orizzontale. La navigazione inferiore occupa circa 66 px e resta contenuta nei 390 px dello schermo.

Su desktop la stessa navigazione inferiore in stile mobile resta presente anche a circa 979 px. Non è un errore funzionale, ma in fase di design si può valutare una navigazione desktop più capiente, mantenendo quella inferiore sui piccoli schermi.

## 5. Errori console durante questa ricognizione

Non sono emersi nuovi crash React nei percorsi interni esaminati. Restano i `401` verso PostHog `/flags/` già documentati; la loro origine va verificata nella configurazione Emergent/analytics.

## Verifiche ancora escluse

- creazione, modifica e cancellazione di una sessione del diario;
- completamento e invio di un quiz, aggiornamento delle statistiche e nuovi tentativi;
- invio di una nuova domanda al Sensei AI, gestione di attesa/errori/limiti e persistenza della nuova risposta;
- cambio cintura e persistenza del profilo;
- logout e scadenza/revoca del token;
- isolamento dei dati tra due utenti e autorizzazioni lato server;
- struttura, indici, vincoli e migrazioni del database.

Questi test richiedono il codice sorgente e, per le operazioni che scrivono dati o chiamano il provider AI, un piano esplicito con dati fittizi e ripulitura finale.

## Priorità aggiornata

1. Correggere il crash del login sulle risposte `422` e normalizzare gli errori in tutti i moduli.
2. Rendere correttamente e in sicurezza il Markdown del Sensei AI.
3. Correggere label, stati selezionati e navigazione da tastiera dei controlli.
4. Restringere CORS e completare la review di autenticazione, autorizzazioni e database sul backend.
5. Verificare le richieste duplicate e la build di produzione.
6. Completare ottimizzazione immagini/font, metadati e test end-to-end prima di qualsiasi rilascio.
