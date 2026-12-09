import { Link } from 'react-router-dom'
import { BookMarked, GraduationCap, Languages, NotebookPen, Sparkles, ArrowRight } from 'lucide-react'
import { EnsoDecor } from '../components/ui/Enso'
import { BrandLockup } from '../components/ui/Brand'
import { useDocumentTitle } from '../lib/useDocumentTitle'

const FEATURES = [
  {
    icon: BookMarked,
    kanji: '技',
    title: 'Tecniche',
    text: 'Un catalogo originale di immobilizzazioni, proiezioni, armi e ukemi, filtrabile per grado e categoria.',
  },
  {
    icon: Languages,
    kanji: '言',
    title: 'Glossario',
    text: 'Termini, kanji e pronunce dell’aikidō, con ricerca immediata per studio e ripasso.',
  },
  {
    icon: NotebookPen,
    kanji: '記',
    title: 'Diario',
    text: 'Registra ogni sessione: durata, sensazioni, tecniche lavorate. Le statistiche crescono con te.',
  },
  {
    icon: GraduationCap,
    kanji: '問',
    title: 'Quiz',
    text: 'Verifica la comprensione passo dopo passo, con correzioni e spiegazioni dopo l’invio.',
  },
]

const STEPS = [
  { number: '一', title: 'Crea il tuo account', text: 'Scegli il tuo grado attuale: parti dal 6° kyu o riprendi da dove sei.' },
  { number: '二', title: 'Studia e pratica', text: 'Consulta tecniche e glossario, prova i quiz prima di salire sul tatami.' },
  { number: '三', title: 'Lascia traccia', text: 'Ogni sessione nel diario diventa storia della tua pratica e numero nei progressi.' },
]

export default function LandingPage() {
  useDocumentTitle('Aikidō no Michi - Il sentiero quotidiano dell’aikidō')

  return (
    <div className="landing">
      <a className="skip-link" href="#contenuto-landing">
        Salta al contenuto principale
      </a>

      <header className="landing-header">
        <div className="landing-header-inner">
          <span className="brand" aria-hidden="false">
            <BrandLockup markSize={30} />
          </span>
          <nav aria-label="Accesso all’area di studio">
            <ul className="landing-nav">
              <li>
                <Link to="/accesso" className="btn btn-outline btn-sm">
                  Accedi
                </Link>
              </li>
              <li>
                <Link to="/registrati" className="btn btn-primary btn-sm">
                  Crea account
                </Link>
              </li>
            </ul>
          </nav>
        </div>
      </header>

      <main id="contenuto-landing">
        <section className="hero">
          <EnsoDecor className="hero-enso" />
          <div className="hero-copy">
            <p className="hero-eyebrow">
              <span aria-hidden="true">道</span> Il dojo tascabile
            </p>
            <h1>Il tuo aikidō, un respiro alla volta.</h1>
            <p className="hero-lead">
              Studio tecnico, glossario dei termini, diario di allenamento e quiz: tutto ciò che
              serve per accompagnare la pratica sul tatami, dal primo ukemi allo shodan.
            </p>
            <div className="hero-actions">
              <Link to="/registrati" className="btn btn-primary">
                Inizia il percorso
                <ArrowRight size={17} aria-hidden="true" />
              </Link>
              <Link to="/accesso" className="btn btn-ghost">
                Ho già un account
              </Link>
            </div>
            <p className="hero-note">
              I dati restano nel tuo profilo. Nessuna pubblicità, nessun tracciamento.
            </p>
          </div>
        </section>

        <section className="features" aria-labelledby="features-title">
          <h2 id="features-title" className="section-title">
            Quattro strumenti, una sola via
          </h2>
          <ul className="features-grid">
            {FEATURES.map((feature) => (
              <li key={feature.title} className="feature-card watermark" data-kanji={feature.kanji}>
                <span className="feature-icon" aria-hidden="true">
                  <feature.icon size={22} />
                </span>
                <h3>{feature.title}</h3>
                <p>{feature.text}</p>
              </li>
            ))}
          </ul>
        </section>

        <section className="how" aria-labelledby="how-title">
          <h2 id="how-title" className="section-title">
            Come funziona
          </h2>
          <ol className="how-grid">
            {STEPS.map((step) => (
              <li key={step.number} className="how-card">
                <span className="how-number" aria-hidden="true">
                  {step.number}
                </span>
                <h3>{step.title}</h3>
                <p>{step.text}</p>
              </li>
            ))}
          </ol>
        </section>

        <section className="sensei-teaser" aria-labelledby="sensei-title">
          <div className="sensei-card">
            <span className="sensei-icon" aria-hidden="true">
              <Sparkles size={22} />
            </span>
            <div>
              <h2 id="sensei-title">Sensei AI</h2>
              <p>
                Un mentore digitale che rilegge il tuo diario e suggerisce correzioni. È in
                lavorazione: <strong>disponibile nella fase successiva</strong> del progetto.
              </p>
            </div>
            <span className="badge badge-phase">Fase 2</span>
          </div>
        </section>
      </main>

      <footer className="landing-footer">
        <div className="landing-footer-inner">
          <span className="brand brand-footer">
            <BrandLockup markSize={24} />
          </span>
          <p>
            Fase 1: autenticazione, tecniche, glossario, diario, quiz e profilo. Progetto in
            sviluppo locale, nessuna dipendenza da immagini o font esterni.
          </p>
        </div>
      </footer>
    </div>
  )
}
