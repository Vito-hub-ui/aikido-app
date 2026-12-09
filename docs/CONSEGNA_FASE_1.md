# Aikido App — Consegna e verifica fase 1

**Data:** 2026-12-09  
**Stato:** fase 1 completata e collaudata in locale. Nessuna pubblicazione GitHub o online.

## Funzionalità consegnate

- Landing pubblica e design “dojo evoluto” con font e asset locali.
- Registrazione, login, logout e protezione delle route con sessioni in cookie HttpOnly/SameSite=Lax.
- Password Argon2id, token di sessione opachi salvati solo come hash e nessun token in localStorage.
- Dashboard con statistiche e tentativi recenti.
- 14 tecniche con categorie/gradi, filtri e dettagli.
- 40 termini di glossario con ricerca e stato vuoto.
- CRUD completo del diario con aggiornamento delle statistiche.
- 3 quiz da 5/5/4 domande, valutazione lato server e correzioni dopo l'invio.
- Profilo con modifica di nome e cintura.
- Navigazione desktop distinta, bottom navigation mobile e layout responsive.
- Migrazione Alembic, seed idempotente e database SQLite locale pulito.

## Verifica finale ripetuta

- `./scripts/verifica.sh`: **79 test backend superati**, **31 test frontend superati**, build TypeScript/Vite completata.
- Un solo warning backend non bloccante sulla deprecazione del TestClient/httpx di Starlette.
- Database rigenerato: 7 cinture, 14 tecniche, 40 termini e 3 quiz; nessun account o dato di collaudo.
- API del database finale verificate: categorie 5 immobilizzazioni/4 proiezioni/3 armi/2 ukemi, refusi corretti e nessuna risposta corretta esposta prima dell'invio.
- Build senza source map; entry iniziale 314,78 kB (100,28 kB gzip), pagine interne caricate on demand.
- Font locali limitati a latin/latin-ext; 24 file font, CSS 29,41 kB (6,21 kB gzip).

## Collaudo browser

Sono stati verificati con dati fittizi:

- registrazione valida e accesso;
- dominio `.invalid` rifiutato con `422` ed errore associato al campo;
- password errata `401`, email duplicata `409`, login valido `200`;
- logout `204` con redirect immediato e blocco di `/app` per utenti anonimi;
- diario create/patch/delete con risposte `201/200/204` e statistiche coerenti;
- note simili a HTML mostrate come testo senza iniezione;
- quiz completo con punteggio, correzioni e tentativo recente;
- aggiornamento profilo;
- tecniche/filtri/dettaglio e glossario/ricerca/empty state;
- navigazione lazy dopo code-splitting senza errori console;
- viste mobile a 390 px senza overflow orizzontale.

## Lighthouse — build di produzione landing mobile

Singola esecuzione locale dopo code-splitting:

| Metrica | Risultato |
|---|---:|
| Performance | **98** |
| Accessibilità | **100** |
| SEO | **100** |
| FCP | 0,8 s |
| LCP | 0,8 s |
| TBT | 180 ms |
| CLS | 0 |

Report: `report/lighthouse-2026-12-09/landing-mobile-code-splitting.json`. Il confronto precedente è conservato nello stesso percorso: Performance 90 e TBT 430 ms prima dello splitting. Sono dati di laboratorio sulla landing, non una certificazione di tutte le route o degli utenti reali.

## Avvio

Dopo la prima installazione delle dipendenze:

```bash
./scripts/avvia-locale.sh
```

Aprire `http://127.0.0.1:5173/` e creare un account locale. Per la verifica completa:

```bash
./scripts/verifica.sh
```

## Limiti noti e fase successiva

- Sensei AI non incluso per scelta approvata: previsto nella fase 2, senza risposte simulate.
- Nessun rate limiting nella fase 1.
- SQLite è adatto allo sviluppo locale; un deployment multiutente richiederà una strategia database/produzione dedicata.
- Non è presente una suite Playwright E2E: i flussi browser sono stati collaudati manualmente e sono coperti test unitari/integration, inclusi logout ed errori API.
- I punteggi Lighthouse si riferiscono alla landing; le altre viste hanno avuto controlli browser/accessibilità distinti.
- Git è inizializzato ma non è stato creato un commit perché nome/email dell'autore non sono configurati.

## Prima del futuro GitHub

1. Configurare nome/email Git dell'utente e creare il primo commit.
2. Decidere se gli audit storici dell'anteprima Emergent e i report Lighthouse debbano restare nel repository pubblico.
3. Rieseguire controllo segreti e review dei file.
4. Richiedere una nuova conferma esplicita prima di creare repository remoto o pubblicare.
