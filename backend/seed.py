#!/usr/bin/env python3
"""Seed idempotente del catalogo Aikido App (fase 1).

Reperisce solo contenuti mancanti per ID: rilanciarlo non duplica nulla e
non sovrascrive modifiche manuali già presenti nel database.

Uso:
    python seed.py              # solo catalogo (nessun utente)
    python seed.py --demo       # aggiunge l'account demo locale (solo sviluppo)
"""
from __future__ import annotations

import argparse
import os
import secrets
import sys

from app.db import session_scope
from app.models import BELT_ORDER, Belt, GlossaryTerm, Option, Question, Quiz, Technique, User
from app.security import hash_password

# ---------------------------------------------------------------------------
# Cinture: 7 gradi, dal 6° kyu allo shodan
# ---------------------------------------------------------------------------
BELTS = [
    {"id": "6kyu", "name": "6° Kyu", "color": "Bianca", "position": 1,
     "description": "Primo approccio al tatami: si impara a cadere, a salutare e a muoversi in hanmi.", "hex": "#F4F1EA"},
    {"id": "5kyu", "name": "5° Kyu", "color": "Bianca con puntale", "position": 2,
     "description": "Consolidamento di ukemi e prime immobilizzazioni guidate dal compagno.", "hex": "#EAE3D4"},
    {"id": "4kyu", "name": "4° Kyu", "color": "Azzurra", "position": 3,
     "description": "Tecniche di base fluide: ikkyo, shihonage e movimenti di tai-sabaki.", "hex": "#8FB6CE"},
    {"id": "3kyu", "name": "3° Kyu", "color": "Verde", "position": 4,
     "description": "Proiezioni più ampie e lavoro a coppia con attacchi multipli coordinati.", "hex": "#9DBE8F"},
    {"id": "2kyu", "name": "2° Kyu", "color": "Marrone", "position": 5,
     "description": "Raffinamento di leve e tempi; inizio del lavoro con armi di legno.", "hex": "#9A7B5F"},
    {"id": "1kyu", "name": "1° Kyu", "color": "Marrone scuro", "position": 6,
     "description": "Revisione completa del programma: fluidità, centratura e capacità di guidare uke.", "hex": "#6E5140"},
    {"id": "shodan", "name": "Shodan", "color": "Nera", "position": 7,
     "description": "Primo grado dan: studio autonomo, responsabilità verso i più esperti e i principianti.", "hex": "#2B2B2B"},
]
# I testi sono contenuti originali a scopo didattico, modificabili liberamente.

# ---------------------------------------------------------------------------
# Tecniche: 14 originali, distribuite su immobilizzazione/proiezione/armi/ukemi
# ---------------------------------------------------------------------------
TECHNIQUES = [
    # --- immobilizzazione ---
    {"id": "ikkyo", "name": "Ikkyo", "kanji": "一教", "category": "immobilizzazione",
     "subtitle": "Prima lezione: controllo di spalla e polso",
     "description": "Lezione fondamentale in cui, accompagnando il braccio di uke sopra la testa, si crea una leva dolce su spalla e polso che porta il compagno al suolo in controllo prono.",
     "tip": "Lavora con il peso del corpo, non con la forza delle braccia: tieni i gomiti bassi e resta in hanmi.",
     "steps": [
         "Entra in irimi incrociando il passo avanzato verso l'angolo esterno.",
         "Separa il polso di uke con te-gatame e alza il suo braccio sopra la testa.",
         "Estendi le braccia a Y e abbassa il baricentro accompagnando il gomito.",
         "Accompagna uke prono e chiudi il controllo con una pressione costante.",
     ],
     "belts": ["6kyu", "5kyu", "4kyu"]},
    {"id": "nikyo", "name": "Nikyo", "kanji": "二教", "category": "immobilizzazione",
     "subtitle": "Seconda lezione: leva sul polso in rotazione",
     "description": "Controllo che usa una doppia presa sui polsi con rotazione pronatoria: il dolore moderato guida uke in cerchio fino al suolo senza bisogno di forza.",
     "tip": "Le due mani formano un'unica leva: se stringi troppo, uke resiste; se coordini i fianchi, segue da solo.",
     "steps": [
         "Blocca il polso attaccato con la mano superiore e appoggia l'altra sul secondo polso.",
         "Ruota entrambi i polsi verso l'esterno mantenendo il contatto continuo.",
         "Cammina in cerchio attorno a uke piegandogli il braccio verso il fianco.",
         "Depositalo prono mantenendo la leva fino al controllo finale.",
     ],
     "belts": ["5kyu", "4kyu", "3kyu"]},
    {"id": "sankyo", "name": "Sankyo", "kanji": "三教", "category": "immobilizzazione",
     "subtitle": "Terza lezione: torsione a chiave del polso",
     "description": "Il polso di uke viene portato in posizione di kote-hineri, una rotazione a chiave dell'avambraccio: la leva verticale lo costringe a rannicchiarsi e a seguire il movimento.",
     "tip": "Immagina di girare una maniglia: piccolo arco, asse costante, pressione lenta.",
     "steps": [
         "Cattura il polso e ruotalo con il mignolo verso il basso.",
         "Alza la leva portandola davanti all'orecchio di uke.",
         "Avanza in tenkan mantenendo la torsione costante.",
         "Abbassa lungo la linea verticale e controlla prono.",
     ],
     "belts": ["4kyu", "3kyu", "2kyu"]},
    {"id": "yonkyo", "name": "Yonkyo", "kanji": "四教", "category": "immobilizzazione",
     "subtitle": "Quarta lezione: pressione sul nervo radiale dell'avambraccio",
     "description": "Controllo che unisce la leva di nikyo a una pressione sul lato interno dell'avambraccio (punto di pressione), efficace per guidare uke al suolo o in piedi.",
     "tip": "La pressione va dosata: in un dojo principianti è sufficiente il contatto, non il dolore.",
     "steps": [
         "Inserisci il pollice di tori sul lato interno del polso di uke.",
         "Fissa la presa con le quattro dita sopra e il pollice sotto.",
         "Avanza ruotando i fianchi e alza leggermente la leva.",
         "Guida uke dove desideri mantenendo il contatto continuo.",
     ],
     "belts": ["3kyu", "2kyu"]},
    {"id": "udegarami", "name": "Ude-garami", "kanji": "腕絡み", "category": "immobilizzazione",
     "subtitle": "Avvolgimento del braccio",
     "description": "Tori intreccia il proprio braccio attorno a quello di uke formando una vite naturale: ruotando il busto, il groviglio si tendere e uke viene proiettato senza leva dolorosa.",
     "tip": "L'avvolgimento nasce dal centro del corpo: se giri solo il braccio, la vite si apre.",
     "steps": [
         "Incrocia il tuo braccio sotto quello di uke dopo averne deviato l'attacco.",
         "Fissa la sua mano o il suo polso contro il tuo fianco.",
         "Ruota il busto nella direzione dell'intreccio.",
         "Estendi l'asse e accompagna la proiezione laterale.",
     ],
     "belts": ["3kyu", "2kyu", "shodan"]},
    # --- proiezione ---
    {"id": "kotegaeshi", "name": "Kote-gaeshi", "kanji": "小手返し", "category": "proiezione",
     "subtitle": "Rotazione inversa del polso",
     "description": "Tori intercetta l'attacco, ruota il polso di uke verso l'esterno in un ampio movimento circolare e lo proietta o lo immobilizza a seconda della distanza.",
     "tip": "Segui l'energia dell'attacco invece di fermarla: il cerchio fa tutto il lavoro.",
     "steps": [
         "Entra lateralmente deviando l'attacco con ikkyo-morote.",
         "Cattura entrambe le mani di uke e ruota il polso verso il suo gomito.",
         "Abbassati in un ampio arco discendente.",
         "A terra, aggiusta la leva e chiudi il controllo.",
     ],
     "belts": ["4kyu", "3kyu", "1kyu"]},
    {"id": "shihonage", "name": "Shiho-nage", "kanji": "四方投げ", "category": "proiezione",
     "subtitle": "Proiezione nelle quattro direzioni",
     "description": "Dopo aver portato il braccio di uke dietro la spalla come una spada caricata, tori piega le ginocchia e lo rilascia in diagonale, proiettandolo alle proprie spalle.",
     "tip": "Il pugno di uke deve scivolare vicino alla tua spalla: se resta lontano, perdi la leva.",
     "steps": [
         "Afferra il polso e il gomito di uke e sali con il braccio oltre la tua spalla.",
         "Entra in tenkan sotto il suo braccio ruotando di 180 gradi.",
         "Carica la posizione con il gomito alto e il peso sulle gambe.",
         "Estendi verso il basso in diagonale e rilascia la proiezione.",
     ],
     "belts": ["5kyu", "4kyu", "3kyu"]},
    {"id": "kaitenage", "name": "Kaiten-nage", "kanji": "回転投げ", "category": "proiezione",
     "subtitle": "Proiezione a rotazione",
     "description": "Variante di shihonage eseguita in coppia sul posto: tori ruota il proprio busto facendo roteare uke attorno a sé, come una giostra, e lo posiziona al suolo.",
     "tip": "Ruota attorno al tuo asse verticale, non in avanti: il piede posteriore resta un perno.",
     "steps": [
         "Carica il braccio di uke dietro la spalla come nello shihonage.",
         "Abbassati sulle ginocchia unendo i palmi davanti a te.",
         "Ruota il busto di 180 gradi trascinando uke nel cerchio.",
         "Risali accompagnando la spalla di uke verso il tatami.",
     ],
     "belts": ["3kyu", "2kyu"]},
    {"id": "iriminage", "name": "Irimi-nage", "kanji": "入身投げ", "category": "proiezione",
     "subtitle": "Proiezione con entrata profonda",
     "description": "Tori entra con un passo deciso oltre l'attacco, devia il braccio di uke lungo la propria schiena e chiude il percorso della proiezione finendo dietro le sue spalle.",
     "tip": "Entra profondo: la potenza della proiezione è nel passo, non nella spinta delle braccia.",
     "steps": [
         "All'attacco, avanza con un ampio passo diagonale dentro la guardia.",
         "Guida il braccio di uke lungo il tuo fianco posteriore.",
         "Completa l'entrata ruotando i fianchi oltre la sua spalla.",
         "Chiudi con le mani sul suo gomito e sulla spalla accompagnando la caduta.",
     ],
     "belts": ["2kyu", "1kyu", "shodan"]},
    # --- armi ---
    {"id": "aiki-ken", "name": "Aiki-ken", "kanji": "合気剣", "category": "armi",
     "subtitle": "Fondamenti della spada armoniosa",
     "description": "Lavoro individuale e a coppia con il bokken: suburi, tagli shomen e yokomen, esquive. Educa la postura della spada, la distanza e la linea del taglio.",
     "tip": "La spada è un'estensione delle braccia: tieni la punta viva e le spalle basse.",
     "steps": [
         "Assumi chudan-no-kamae con il bokken davanti al centro.",
         "Esegui suburi shomen con taglio verticale controllato.",
         "Aggiungi yokomen-uchi in diagonale ruotando dai fianchi.",
         "Combina tai-sabaki e parata sul taglio del compagno.",
     ],
     "belts": ["2kyu", "1kyu"]},
    {"id": "aiki-jo", "name": "Aiki-jo", "kanji": "合気杖", "category": "armi",
     "subtitle": "Fondamenti del bastone armonioso",
     "description": "Trenta movimenti base con il jo: attacchi di punta, colpi, parate e rotazioni. Allena la gestione della distanza lunga e la continuità del movimento.",
     "tip": "Ruota il jo attorno alle mani, non attorno al corpo: le due estremità lavorano sempre.",
     "steps": [
         "Impugna il jo con le mani divise e l'asse inclinato.",
         "Esegui hasso-gamae frontali e laterali.",
         "Prosegui con colpi tsuki e uchikomi binari.",
         "Chiudi con rotazioni continue del bastone attorno alle mani.",
     ],
     "belts": ["1kyu", "shodan"]},
    {"id": "jodori", "name": "Jo-dori", "kanji": "杖取り", "category": "armi",
     "subtitle": "Disarmo del bastone",
     "description": "Sequenza a coppia in cui uke attacca con il jo e tori, entrato nella guardia, neutralizza il colpo e sottrae il bastone per immobilizzare uke. Sintesi di tutti i principi applicati alle armi.",
     "tip": "Non tirare il bastone: togli la presa alle mani di uke muovendo il suo corpo.",
     "steps": [
         "Accogli l'attacco spostandoti sulla linea tangenziale.",
         "Devia il jo con una mano e proteggi la tua testa con l'altra.",
         "Ruota il polso di uke che impugna il bastone.",
         "Sottrai il jo e chiudi in osae immobilizzando.",
     ],
     "belts": ["shodan"]},
    # --- ukemi ---
    {"id": "mae-ukemi", "name": "Mae-ukemi", "kanji": "前受け身", "category": "ukemi",
     "subtitle": "Capovolta in avanti protetta",
     "description": "Rotolamento frontale che protegge il capo e gli organi: la mano tocca terra a mazzapicchio, il mento cerca il petto e la schiena curva distribuisce l'impatto.",
     "tip": "Batti il palmo aperto a fine rotolamento: è il tuo airbag acustico e protegge i polsi.",
     "steps": [
         "Cammina in affondo e inclina il busto oltre il ginocchio avanzato.",
         "Appoggia la mano a cucchiaio sotto la spalla opposta.",
         "Porta il mento al petto e piega la schiena a arco.",
         "Ruota sulla spalla e risali senza appoggiare il ginocchio.",
     ],
     "belts": ["6kyu", "5kyu"]},
    {"id": "yoko-ukemi", "name": "Yoko-ukemi", "kanji": "横受け身", "category": "ukemi",
     "subtitle": "Caduta laterale di sicurezza",
     "description": "La caduta più usata nelle proiezioni: si scivola lateralmente con il braccio basso che percuote il tatami, il corpo compatto e la testa che non tocca mai il suolo.",
     "tip": "Ruota il busto mentre cadi: atterra sull'avambraccio e sulla schiena laterale, mai sul fianco nudo.",
     "steps": [
         "Unisci i piedi e lascia partire la spinta della proiezione.",
         "Piega il busto di lato e chiudi il mento.",
         "Percuoti il tatami con l'avambraccio aperto.",
         "Raccogli le gambe al petto e risali in hanmi.",
     ],
     "belts": ["6kyu", "5kyu", "4kyu"]},
]

# ---------------------------------------------------------------------------
# Glossario: 32 termini originali
# ---------------------------------------------------------------------------
GLOSSARY = [
    {"id": "aikido", "term": "Aikido", "kanji": "合気道", "pronunciation": "ai-ki-dò", "category": "filosofia", "translation": "Via dell'armonia con l'energia vitale: arte marziale fondata da Morihei Ueshiba."},
    {"id": "ai", "term": "Ai", "kanji": "合", "pronunciation": "a-i", "category": "filosofia", "translation": "Armonia, incontro, accordo: unire la propria forza a quella dell'altro senza scontrarsi."},
    {"id": "ki", "term": "Ki", "kanji": "気", "pronunciation": "ki", "category": "filosofia", "translation": "Energia vitale, respiro, intenzione: il flusso che si apprende a guidare."},
    {"id": "do", "term": "Do", "kanji": "道", "pronunciation": "dò", "category": "filosofia", "translation": "Via, cammino: la disciplina come percorso di crescita continua."},
    {"id": "dojo", "term": "Dojo", "kanji": "道場", "pronunciation": "dò-djò", "category": "pratica", "translation": "Luogo della Via: la sala di allenamento con il tatami."},
    {"id": "sensei", "term": "Sensei", "kanji": "先生", "pronunciation": "sen-sèi", "category": "ruoli", "translation": "Maestro: letteralmente 'colui che è nato prima' sul cammino."},
    {"id": "sempai", "term": "Sempai", "kanji": "先輩", "pronunciation": "sem-pai", "category": "ruoli", "translation": "Compagno più anziano per grado o per esperienza di pratica."},
    {"id": "kohai", "term": "Kohai", "kanji": "後輩", "pronunciation": "ko-hai", "category": "ruoli", "translation": "Compagno più giovane: da accogliere e accompagnare."},
    {"id": "uke", "term": "Uke", "kanji": "受け", "pronunciation": "u-kè", "category": "ruoli", "translation": "Chi riceve la tecnica e cade: ruolo attivo quanto quello di chi esegue."},
    {"id": "nage", "term": "Nage", "kanji": "投げ", "pronunciation": "na-gè", "category": "ruoli", "translation": "Chi esegue la proiezione."},
    {"id": "tori", "term": "Tori", "kanji": "取り", "pronunciation": "tò-ri", "category": "ruoli", "translation": "Chi 'prende', cioè conduce la tecnica sul compagno."},
    {"id": "rei", "term": "Rei", "kanji": "礼", "pronunciation": "rè-i", "category": "etichetta", "translation": "Saluto: apre e chiude ogni sessione, segna il rispetto reciproco."},
    {"id": "ritsurei", "term": "Ritsurei", "kanji": "立礼", "pronunciation": "rit-su-rè-i", "category": "etichetta", "translation": "Saluto in piedi dalla posizione di attesa."},
    {"id": "zarei", "term": "Zarei", "kanji": "座礼", "pronunciation": "za-rè-i", "category": "etichetta", "translation": "Saluto in ginocchio (seiza) verso il kamiza e il maestro."},
    {"id": "seiza", "term": "Seiza", "kanji": "正座", "pronunciation": "sèi-za", "category": "etichetta", "translation": "Seduta formale in ginocchio usata per spiegare e salutare."},
    {"id": "kamiza", "term": "Kamiza", "kanji": "神座", "pronunciation": "ka-mì-za", "category": "etichetta", "translation": "Parete d'onore del dojo, verso cui si rivolge il saluto."},
    {"id": "gi", "term": "Gi", "kanji": "着", "pronunciation": "gì", "category": "abbigliamento", "translation": "Uniforme di cotone rinforzato per la pratica."},
    {"id": "hakama", "term": "Hakama", "kanji": "袴", "pronunciation": "ha-ka-ma", "category": "abbigliamento", "translation": "Larghi pantaloni plissettati neri o blu indossati dai gradi dan."},
    {"id": "obi", "term": "Obi", "kanji": "帯", "pronunciation": "ò-bi", "category": "abbigliamento", "translation": "Cintura che indica il grado raggiunto."},
    {"id": "hanmi", "term": "Hanmi", "kanji": "半身", "pronunciation": "han-mi", "category": "movimento", "translation": "Postura frontale-obliqua: si presenta al compagno il profilo minimo."},
    {"id": "shizentai", "term": "Shizentai", "kanji": "自然体", "pronunciation": "sci-zen-tai", "category": "movimento", "translation": "Postura naturale e pronta, con il peso distribuito."},
    {"id": "tai-sabaki", "term": "Tai-sabaki", "kanji": "体捌き", "pronunciation": "tai-sa-ba-ki", "category": "movimento", "translation": "Movimento rotatorio del corpo che sposta dalla linea dell'attacco."},
    {"id": "irimi", "term": "Irimi", "kanji": "入り身", "pronunciation": "i-ri-mi", "category": "movimento", "translation": "Entrata: passo profondo che porta dietro l'avversario."},
    {"id": "tenkan", "term": "Tenkan", "kanji": "転換", "pronunciation": "ten-kan", "category": "movimento", "translation": "Conversione: pivot di 180 gradi sull'avampiede posteriore."},
    {"id": "awase", "term": "Awase", "kanji": "合わせ", "pronunciation": "a-wa-sè", "category": "principi", "translation": "Unire i tempi: sincronizzarsi sul ritmo dell'attacco."},
    {"id": "musubi", "term": "Musubi", "kanji": "結び", "pronunciation": "mu-su-bi", "category": "principi", "translation": "Connessione: il legame non interrotto tra tori e uke."},
    {"id": "kotodama", "term": "Kotodama", "kanji": "言霊", "pronunciation": "ko-to-da-ma", "category": "filosofia", "translation": "Spirito delle parole: per il fondatore suono e intenzione plasmano l'energia."},
    {"id": "zanshin", "term": "Zanshin", "kanji": "残心", "pronunciation": "zan-sin", "category": "principi", "translation": "Attenzione residua: presenza vigile anche dopo la fine della tecnica."},
    {"id": "tsuki", "term": "Tsuki", "kanji": "突き", "pronunciation": "tsu-ki", "category": "attacchi", "translation": "Spinta diretta, tipicamente al ventre o al viso."},
    {"id": "shomen-uchi", "term": "Shomen-uchi", "kanji": "正面打ち", "pronunciation": "scio-men u-chi", "category": "attacchi", "translation": "Colpo verticale al capo, come il taglio di una spada."},
    {"id": "yokomen-uchi", "term": "Yokomen-uchi", "kanji": "横面打ち", "pronunciation": "yo-ko-men u-chi", "category": "attacchi", "translation": "Colpo diagonale alla tempia o alla spalla."},
    {"id": "grab-dori", "term": "Katate-dori", "kanji": "片手取り", "pronunciation": "ka-ta-tè dò-ri", "category": "attacchi", "translation": "Presa di un solo polso: l'attacco di partenza più studiato."},
    {"id": "jo", "term": "Jo", "kanji": "杖", "pronunciation": "djo", "category": "armi", "translation": "Bastone di legno lungo circa 128 cm."},
    {"id": "ken", "term": "Ken", "kanji": "剣", "pronunciation": "ken", "category": "armi", "translation": "Spada: nella pratica si usa il bokken di legno."},
    {"id": "bokken", "term": "Bokken", "kanji": "木剣", "pronunciation": "bok-ken", "category": "armi", "translation": "Spada di legno per il lavoro sicuro a coppia."},
    {"id": "suburi", "term": "Suburi", "kanji": "素振り", "pronunciation": "su-bu-ri", "category": "armi", "translation": "Tagli ripetuti da soli per educare la linea della spada."},
    {"id": "kamae", "term": "Kamae", "kanji": "構え", "pronunciation": "ka-ma-è", "category": "armi", "translation": "Postura d'attesa con arma o a mani nude."},
    {"id": "waza", "term": "Waza", "kanji": "技", "pronunciation": "uà-za", "category": "pratica", "translation": "Tecnica: ogni forma di controllo o proiezione."},
    {"id": "kata", "term": "Kata", "kanji": "形", "pronunciation": "kà-ta", "category": "pratica", "translation": "Forma ripetuta che conserva la tecnica nella sua struttura."},
    {"id": "randori", "term": "Randori", "kanji": "乱取り", "pronunciation": "ran-dò-ri", "category": "pratica", "translation": "Pratica libera contro più attacchi simultanei."},
]

# ---------------------------------------------------------------------------
# Quiz: 3 batterie da 5, 5 e 4 domande; mai risposte esposte al client
# ---------------------------------------------------------------------------
# Ogni domanda: (id, prompt, spiegazione, [(opt_id, testo, corretto?)...])
QUIZZES = [
    {
        "id": "quiz-fondamenti",
        "title": "Fondamenti dell'Aikido",
        "level": "principianti",
        "description": "Le basi: storia, luoghi, ruoli e principio guida della disciplina.",
        "questions": [
            ("q-f1", "Cosa significa letteralmente «Aikido»?",
             "Ai (armonia) + ki (energia vitale) + do (via): il cammino per armonizzarsi con l'energia.",
             [("q-f1-a", "Via dell'armonia con l'energia vitale", True),
              ("q-f1-b", "Via della mano vuota", False),
              ("q-f1-c", "Arte del duello rituale", False),
              ("q-f1-d", "Disciplina della competizione leale", False)]),
            ("q-f2", "Chi è considerato il fondatore dell'Aikido?",
             "Morihei Ueshiba (1883-1969) sviluppò l'arte dalle scuole di ju-jutsu e ken-jutsu studiate.",
             [("q-f2-a", "Jigoro Kano", False),
              ("q-f2-b", "Gichin Funakoshi", False),
              ("q-f2-c", "Morihei Ueshiba", True),
              ("q-f2-d", "Takeda Sokaku", False)]),
            ("q-f3", "Che cos'è il dojo?",
             "Dojo è il 'luogo della via': la sala tatami dove si pratica e si condivide l'etichetta.",
             [("q-f3-a", "La sala di allenamento", True),
              ("q-f3-b", "Il saluto iniziale", False),
              ("q-f3-c", "La divisa di cotone", False),
              ("q-f3-d", "Il grado del maestro", False)]),
            ("q-f4", "Nella pratica a coppia, chi è uke?",
             "Uke è la persona che riceve la tecnica: cade in sicurezza e permette all'altro di studiare.",
             [("q-f4-a", "Chi esegue la proiezione", False),
              ("q-f4-b", "Chi riceve la tecnica", True),
              ("q-f4-c", "Chi arbitra l'incontro", False),
              ("q-f4-d", "Chi tiene il tempo musicale", False)]),
            ("q-f5", "Quale elemento distingue l'Aikido dagli sport da combattimento?",
             "L'Aikido non ammette gare: si studia in cooperazione, proteggendo anche chi attacca.",
             [("q-f5-a", "L'assenza di competizione e la ricerca dell'armonia", True),
              ("q-f5-b", "La ricerca del knock-out", False),
              ("q-f5-c", "L'uso esclusivo di percussioni", False),
              ("q-f5-d", "Il punteggio ai punti", False)]),
        ],
    },
    {
        "id": "quiz-tecniche",
        "title": "Tecniche e categorie",
        "level": "intermedio",
        "description": "Riconoscere immobilizzazioni, proiezioni, armi e cadute.",
        "questions": [
            ("q-t1", "A quale categoria appartiene ikkyo?",
             "Ikkyo è la prima delle lezioni di controllo: una leva dolce su spalla e polso.",
             [("q-t1-a", "Immobilizzazione", True),
              ("q-t1-b", "Proiezione", False),
              ("q-t1-c", "Lavoro con le armi", False),
              ("q-t1-d", "Caduta", False)]),
            ("q-t2", "Che cosa significa shihonage?",
             "Shihonage = proiezione nelle quattro direzioni: il braccio di uke viene caricato dietro la spalla.",
             [("q-t2-a", "Ritorno del polso", False),
              ("q-t2-b", "Proiezione nelle quattro direzioni", True),
              ("q-t2-c", "Entrata sul fianco", False),
              ("q-t2-d", "Prima tecnica del maestro", False)]),
            ("q-t3", "Quale articolazione controlla principalmente kotegaeshi?",
             "Kote = polso/mano: kotegaeshi ruota il polso di uke verso l'esterno.",
             [("q-t3-a", "Il polso", True),
              ("q-t3-b", "La caviglia", False),
              ("q-t3-c", "Il ginocchio", False),
              ("q-t3-d", "Il collo", False)]),
            ("q-t4", "Quale di queste voci appartiene alla categoria armi?",
             "Aiki-jo è il lavoro fondamentale con il bastone; le altre sono cadute, posture o leve.",
             [("q-t4-a", "Mae-ukemi", False),
              ("q-t4-b", "Aiki-jo", True),
              ("q-t4-c", "Hanmi", False),
              ("q-t4-d", "Irimi", False)]),
            ("q-t5", "Perché si allenano le cadute (ukemi) prima delle tecniche?",
             "Saper cadere protegge il corpo e rende possibile uno studio intenso e sicuro.",
             [("q-t5-a", "Per proteggere il corpo e rendere sicura la pratica", True),
              ("q-t5-b", "Per stancare prima il compagno", False),
              ("q-t5-c", "Per guadagnare punti", False),
              ("q-t5-d", "Solo per i bambini", False)]),
        ],
    },
    {
        "id": "quiz-glossario",
        "title": "Glossario essenziale",
        "level": "avanzato",
        "description": "Termini giapponesi: postura, etichetta, principi e armi.",
        "questions": [
            ("q-g1", "Che postura indica «hanmi»?",
             "Hanmi = mezzo corpo: posizione triangolare che presenta il profilo minimo.",
             [("q-g1-a", "Una guardia con il jo", False),
              ("q-g1-b", "Un saluto in ginocchio", False),
              ("q-g1-c", "Una postura obliqua di profilo", True),
              ("q-g1-d", "Una presa al polso", False)]),
            ("q-g2", "Che cosa esprime «rei», il saluto?",
             "Rei racchiude gratitudine, rispetto e disponibilità allo studio comune.",
             [("q-g2-a", "Rispetto, gratitudine e inizio/termine della pratica", True),
              ("q-g2-b", "Una richiesta di combattimento", False),
              ("q-g2-c", "Un errore corretto", False),
              ("q-g2-d", "Un inchino dovuto solo al maestro", False)]),
            ("q-g3", "Che cos'è il kotodama?",
             "Il 'suono creatore delle parole': concetto caro al fondatore, legato a sillabe e intenzione.",
             [("q-g3-a", "Un tipo di bokken", False),
              ("q-g3-b", "Il principio creatore della parola e del suono", True),
              ("q-g3-c", "Una sequenza di colpi di jo", False),
              ("q-g3-d", "Un esercizio respiratorio", False)]),
            ("q-g4", "Qual è la differenza tra ken e jo?",
             "Ken indica la spada (in dojo si usa il bokken), jo il bastone lungo.",
             [("q-g4-a", "Ken è il bastone, jo è il pugnale", False),
              ("q-g4-b", "Sono due nomi della stessa arma", False),
              ("q-g4-c", "Ken è la spada, jo è il bastone", True),
              ("q-g4-d", "Entrambi indicano il tappetino", False)]),
        ],
    },
]


def _ensure_belts(db) -> int:
    created = 0
    for item in BELTS:
        if db.get(Belt, item["id"]) is None:
            db.add(Belt(**item))
            created += 1
    db.flush()  # rende le cinture visibili alle associazioni successive
    return created


def _ensure_techniques(db) -> int:
    created = 0
    for item in TECHNIQUES:
        existing = db.get(Technique, item["id"])
        if existing is None:
            tech = Technique(
                id=item["id"], name=item["name"], kanji=item["kanji"],
                category=item["category"], subtitle=item["subtitle"],
                description=item["description"], tip=item["tip"], steps=item["steps"],
            )
            tech.belts = [db.get(Belt, b) for b in item["belts"]]
            db.add(tech)
            created += 1
    return created


def _ensure_glossary(db) -> int:
    created = 0
    for item in GLOSSARY:
        if db.get(GlossaryTerm, item["id"]) is None:
            db.add(GlossaryTerm(**item))
            created += 1
    return created


def _ensure_quizzes(db) -> int:
    created = 0
    for quiz_def in QUIZZES:
        if db.get(Quiz, quiz_def["id"]) is not None:
            continue
        quiz = Quiz(id=quiz_def["id"], title=quiz_def["title"], level=quiz_def["level"],
                    description=quiz_def["description"])
        db.add(quiz)
        for qpos, (qid, prompt, explanation, options) in enumerate(quiz_def["questions"], start=1):
            question = Question(id=qid, quiz_id=quiz.id, prompt=prompt,
                                explanation=explanation, position=qpos)
            db.add(question)
            for opos, (oid, text, correct) in enumerate(options, start=1):
                db.add(Option(id=oid, question_id=qid, text=text, is_correct=correct, position=opos))
        created += 1
    return created


def ensure_demo_user(db) -> None:
    """Account demo SOLO se richiesto esplicitamente (--demo). Mai nel seed base."""
    email = os.getenv("AIKODO_DEMO_EMAIL", "demo@aikido-app.dev").strip().lower()
    password = os.getenv("AIKODO_DEMO_PASSWORD", "") or secrets.token_urlsafe(12)
    if db.query(User).filter(User.email == email).first():
        print(f"[seed] utente demo già esistente: {email}")
        return
    db.add(User(name="Dimostrazione", email=email,
                password_hash=hash_password(password), belt_level="6kyu"))
    print(f"[seed] creato utente demo locale: {email}")
    if not os.getenv("AIKODO_DEMO_PASSWORD"):
        print(f"[seed] password generata (non persistita altrove): {password}")


def run(with_demo: bool = False) -> None:
    with session_scope() as db:
        created = {"belts": _ensure_belts(db), "techniques": _ensure_techniques(db),
                   "glossary": _ensure_glossary(db), "quizzes": _ensure_quizzes(db)}
        db.flush()
        if with_demo:
            ensure_demo_user(db)
    print("[seed] completato:", created, "— (0 = già presente, idempotente)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed catalogo Aikido App")
    parser.add_argument("--demo", action="store_true",
                        help="crea anche un account demo locale (solo sviluppo)")
    args = parser.parse_args()
    sys.exit(run(with_demo=args.demo))
