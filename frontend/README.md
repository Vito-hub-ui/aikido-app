# Aikidō no Michi — Frontend (fase 1)

Applicazione React + TypeScript + Vite dell'area di studio **Aikidō no Michi**
(*La Via dell'Armonia*). Nome tecnico del progetto: **Aikido App**, slug `aikido-app`.
Il brand visibile (header, landing, auth, footer, favicon) usa il lockup SVG con il
kanji 合 in riquadro rosso scuro, generato localmente senza asset remoti.
Contract API di riferimento: [`../docs/API_FASE_1.md`](../docs/API_FASE_1.md).

## Avvio in sviluppo

```bash
npm install
npm run dev        # Vite su http://localhost:5173, proxy /api -> http://127.0.0.1:8000
```

Il backend FastAPI deve essere in esecuzione sulla porta 8000 (vedi `../backend/`).
L'autenticazione usa il cookie di sessione `aikodo_session`: nessun token in localStorage.

## Comandi

| Comando           | Scopo                                        |
| ----------------- | -------------------------------------------- |
| `npm run dev`     | server di sviluppo con proxy `/api`          |
| `npm run test`    | suite Vitest + Testing Library               |
| `npm run typecheck` | controllo tipi TypeScript                  |
| `npm run build`   | build di produzione in `dist/` (senza source map) |
| `npm run preview` | anteprima locale della build                 |

## Struttura

```
src/
├── api/          # client fetch (/api/v1), normalizzazione errori, chiavi query
├── auth/         # AuthContext (cookie), RequireAuth, watchdog 401
├── components/
│   ├── layout/   # AppShell: top nav desktop + bottom nav mobile
│   └── ui/       # TextField, RadioChips, ToggleChips, Alert, Enso, stati
├── lib/          # cinture fallback, format date/durate, useDocumentTitle
├── pages/        # Landing, accesso, registrati, 404
│   └── app/      # dashboard, tecniche, glossario, diario, quiz, profilo
├── styles/       # CSS custom con design token "dojo evoluto"
└── test/         # setup Vitest
```

## Scelte di design

- Palette avorio/inchiostro/rosso vermiglio, Cormorant Garamond + Manrope da `@fontsource`
  (zero richieste CDN, zero immagini remote).
- Errori API normalizzati sempre in stringe leggibili; i campi di validazione vengono
  mostrati sotto l'input corrispondente.
- Le mutation invalidano le query correlate: diario → `journal` + `stats`;
  invio quiz → `stats`; profilo → cache `me`.
- Sensei AI: solo card informativa "Fase 2", nessuna chiamata.
- Accessibilità: `lang="it"`, un H1 per vista, landmark, label associate,
  `autocomplete`, focus visibile, radiogroup nativi, `aria-pressed` per la selezione multipla,
  `prefers-reduced-motion` rispettato.
