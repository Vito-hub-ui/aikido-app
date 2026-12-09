import { Link } from 'react-router-dom'
import { MichiMark } from '../components/ui/Brand'
import { useDocumentTitle } from '../lib/useDocumentTitle'

export default function NotFoundPage() {
  useDocumentTitle('Pagina non trovata · Aikidō no Michi')
  return (
    <main className="center-screen notfound">
      <div className="notfound-card">
        <MichiMark size={52} />
        <h1>Questa via non esiste</h1>
        <p>La pagina che cerchi è stata rimossa o l’indirizzo non è corretto.</p>
        <Link to="/" className="btn btn-primary">
          Torna all’inizio
        </Link>
      </div>
    </main>
  )
}
