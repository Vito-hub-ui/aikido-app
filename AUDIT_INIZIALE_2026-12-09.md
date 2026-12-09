# Aikodo — Audit iniziale

**Data:** 2026-12-09  
**URL verificato:** https://harmony-training.preview.emergentagent.com/  
**Stato:** prima ricognizione della parte pubblica; integrata successivamente con la [verifica delle funzioni interne](./VERIFICA_FUNZIONI_INTERNE_2026-12-09.md).

## Ambito e limiti

Sono state esaminate home, registrazione e accesso, su desktop e con viewport mobile da 390 × 844 px. La validazione dei campi obbligatori è stata provata senza inviare dati. Sono stati effettuati due soli tentativi di accesso con indirizzi e password fittizi, senza creare account e senza utilizzare credenziali reali.

Al momento di questa prima sezione non erano ancora state verificate le aree autenticate. La successiva ricognizione con account di test è documentata in [VERIFICA_FUNZIONI_INTERNE_2026-12-09.md](./VERIFICA_FUNZIONI_INTERNE_2026-12-09.md); persistenza, autorizzazioni approfondite e database restano da esaminare nei sorgenti e con test dedicati.

## Esiti positivi verificati

- Identità visiva coerente con il tema Aikidō: palette, tipografia e immagini formano un insieme riconoscibile.
- Home chiara nella proposta: libreria tecniche, glossario/quiz, diario e Sensei AI sono presentati in modo comprensibile.
- Registrazione e accesso hanno campi obbligatori con validazione HTML funzionante; il submit a campi vuoti non genera richieste API.
- Il layout di accesso a 390 px non presenta overflow orizzontale; l'immagine decorativa viene rimossa e il modulo resta utilizzabile.
- Una normale richiesta di accesso con credenziali non valide produce il toast **“Credenziali non valide”** senza bloccare la pagina.

## 1. Priorità alta — il login va in errore sulle risposte API 422

### Riproduzione

1. Aprire `/accedi`.
2. Inserire `aikodo-test-invalid@example.invalid` e una password fittizia.
3. Il campo HTML `type="email"` accetta il formato e consente l'invio.
4. Il backend risponde `422` a `POST /api/auth/login` con `detail` costituito da un array di oggetti di validazione.

### Risultato attuale

React genera un errore non gestito:

```text
Objects are not valid as a React child (found: object with keys {type, loc, msg, input, ctx})
```

Nell'anteprima compare l'overlay degli errori di sviluppo e l'applicazione non resta utilizzabile senza ricaricamento.

### Test di confronto

Con un indirizzo fittizio in formato standard la stessa API risponde `401` con:

```json
{"detail":"Credenziali non valide"}
```

In questo caso il toast è mostrato correttamente. Il difetto dipende quindi dalla diversa struttura di `detail`: stringa nel `401`, array di oggetti nel `422`.

### Correzione proposta

Centralizzare la normalizzazione degli errori API, almeno nei moduli di autenticazione:

- se `detail` è una stringa, usarla direttamente;
- se è un array, trasformare ogni elemento in un messaggio testuale, associandolo quando possibile al campo indicato da `loc`;
- prevedere sempre un messaggio generico di riserva;
- non renderizzare mai direttamente oggetti o array grezzi in React;
- aggiungere test per `401`, `422`, errore di rete e risposta inattesa;
- valutare un error boundary come protezione aggiuntiva, non come sostituto della correzione.

La stessa verifica va estesa a registrazione e agli altri form, perché potrebbero condividere il medesimo difetto.

## 2. Accessibilità dei form — etichette non associate agli input

Nei moduli esaminati le scritte visive `NOME`, `EMAIL` e `PASSWORD` non risultano etichette HTML associate ai rispettivi campi. Gli input non hanno `id`, `name`, `aria-label` o `autoComplete`; gli attributi `data-testid` utili ai test non sostituiscono un nome accessibile.

Interventi proposti:

- usare `<label htmlFor="…">` collegato a un `id` univoco;
- impostare `autoComplete="name"`, `email`, `new-password` e `current-password` secondo il contesto;
- mantenere i `data-testid` per i test automatici;
- verificare focus visibile, annuncio degli errori e navigazione da tastiera;
- aumentare l'area cliccabile dei link secondari: nel viewport mobile misurato, “Torna” e “Registrati” hanno altezze rispettivamente di circa 15 e 19 px.

## 3. Titolo delle pagine ancora generico

Home, registrazione e accesso espongono tutte:

```text
Emergent | Fullstack App
```

Va sostituito con titoli coerenti, per esempio `Aikidō no Michi` per la home e titoli specifici per le singole viste. Il tag `noindex, nofollow` osservato nelle risposte è appropriato per un'anteprima e non va confuso con la configurazione di una futura versione pubblica.

## 4. Validazione password da chiarire

Il campo password di registrazione è obbligatorio ma non presenta un requisito minimo di lunghezza lato client. Non è stato creato un account per verificare le regole del server. Dal codice e dai test andrà verificata una policy esplicita, applicata soprattutto lato backend, con messaggi coerenti nel frontend.

## 5. Stack e segnalazioni tecniche secondarie

- Il frontend è **React 19** con una build di sviluppo CRA/webpack; dal bundle pubblico si riconoscono anche React Router, TanStack Query, axios, Tailwind, lucide-react e Sonner. Le versioni e la configurazione esatte vanno confermate dai sorgenti.
- Gli asset statici sono serviti con header `x-powered-by: Express`. Questo non dimostra che anche le API usino Express: le risposte di validazione hanno invece una struttura compatibile con FastAPI/Pydantic. Il framework API resta da confermare nel backend.
- La console ha registrato un `401` verso un endpoint PostHog `/flags/`; va verificato se si tratta soltanto di telemetria dell'ambiente Emergent o di una configurazione da correggere. Non è stata osservata una conseguenza diretta sul login.

## 6. Prestazioni dell'anteprima — baseline non rappresentativa della build finale

Una singola esecuzione Lighthouse mobile delegata allo specialista ha misurato **Performance 47**, LCP **6,86 s**, FCP **1,97 s** e TBT **1,5 s**. Sono dati di laboratorio sulla preview di sviluppo, non una previsione dei punteggi di produzione: il bundle non minificato e gli strumenti Emergent incidono molto sui risultati.

Cause individuate:

- `bundle.js` di sviluppo da circa **2,28 MB raw / 397 KB gzip**, con molto JavaScript non utilizzato nella prima vista;
- immagine di sfondo LCP JPEG Unsplash da circa **451 KB**, usata con opacità 20% e non ottimizzata;
- font Manrope e Cormorant Garamond caricati tramite CSS iniettato da JavaScript, mentre il markup precarica Inter 600 non coerente con il design;
- analytics e strumenti dell'ambiente di anteprima aggiungono peso;
- risorse servite con `Cache-Control: no-store`.

Prima del rilascio servono build di produzione, code-splitting, immagini WebP/AVIF dimensionate correttamente, font dichiarati nel markup e una nuova misurazione senza overlay/strumenti di sviluppo.

Il source map `/static/js/bundle.js.map` è attualmente accessibile pubblicamente: verifica diretta **HTTP 200**, `content-length: 2484801`. È normale in sviluppo, ma la pubblicazione dei source map va disabilitata o protetta in produzione secondo la strategia di monitoraggio scelta.

## 7. SEO e accessibilità tecnica

Verifiche dirette sull'HTML pubblico:

- `lang="en"` nonostante i contenuti siano in italiano: va corretto in `lang="it"`;
- meta description ancora `A product of emergent.sh`;
- assenza di canonical e metatag Open Graph nella pagina pubblica;
- rendering interamente client-side e assenza di `<main>` nell'HTML iniziale; nell'audit della home renderizzata è stato segnalato anche il landmark principale mancante;
- favicon non configurata correttamente e assenza di `robots.txt`/`sitemap.xml` nella preview.

Per un'app privata il `noindex` della preview è corretto. Title, description, social card, robots e sitemap andranno progettati soprattutto per l'eventuale landing pubblica, senza rendere indicizzabili le aree riservate.

## 8. Superficie API e dati osservabile senza autenticazione

L'audit tecnico in sola lettura ha rilevato:

- `GET /api/techniques`: 14 tecniche;
- `GET /api/belts`: 7 gradi;
- `GET /api/glossary`: 28 termini;
- le domande dei quiz vengono fornite senza le risposte corrette, con correzione demandata al server: impostazione positiva;
- `/api/auth/me`, `/api/stats`, `/api/journal` e `/api/tutor/history` rifiutano richieste anonime con `401`.

Questi risultati non dimostrano ancora la correttezza delle autorizzazioni per oggetto o tra diversi utenti. Non sono stati testati chat AI, invio quiz, CRUD del diario o cambio cintura.

## 9. Configurazione CORS da restringere prima del rilascio

Un preflight `OPTIONS /api/auth/login` con origine `https://example.com` ha restituito, con verifica diretta:

```text
access-control-allow-origin: https://example.com
access-control-allow-credentials: true
access-control-allow-methods: DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT
```

Il server riflette quindi un'origine arbitraria abilitando anche le credenziali. Va sostituita con una allowlist esplicita degli ambienti autorizzati e con i soli metodi/header necessari. Il rischio concreto dipende dal meccanismo di autenticazione e dall'uso di cookie; la configurazione non va comunque trasferita invariata in produzione.

Il client conserva inoltre il JWT in `localStorage` (`aikido_token`), dove sarebbe leggibile da codice iniettato tramite XSS. Dalla review del backend andranno verificati scadenza, revoca/rotazione, validazione e protezione dagli XSS. Un'eventuale migrazione a cookie `HttpOnly`, `Secure` e `SameSite` va progettata insieme alle difese CSRF, non applicata come sostituzione automatica.

## Prossimi passi necessari

1. Importare in `siti-web/Aikodo/` una copia completa dei sorgenti Emergent: frontend, backend, dipendenze, script di avvio e file di ambiente di esempio **senza segreti**.
2. Programmare sul già disponibile account di prova i test di scrittura ancora esclusi, usando dati fittizi e ripulitura finale.
3. Analizzare schema del database, migrazioni/seed, persistenza, isolamento dei dati tra utenti e gestione degli errori.
4. Preparare una backlog prioritaria e applicare prima la correzione del crash `422`, dopo backup e verifica dei sorgenti.
5. Eseguire test locali prima di qualsiasi aggiornamento online; la pubblicazione richiederà conferma esplicita separata.
