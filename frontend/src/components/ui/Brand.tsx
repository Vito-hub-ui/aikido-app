// Lockup del brand "Aikidō no Michi": riquadro rosso scuro con il kanji 合,
// nome serif e sottotitolo secondario. Solo SVG + testo di sistema: nessuna
// immagine o asset remoto. Il simbolo è decorativo (aria-hidden); il nome
// resta leggibile nel testo e negli aria-label dei link che lo contengono.

export const BRAND_NAME = 'Aikidō no Michi'
export const BRAND_TAGLINE = 'La Via dell\u2019Armonia'

const KANJI_STACK =
  "'Noto Serif CJK JP', 'Noto Sans CJK JP', 'Hiragino Mincho ProN', 'Yu Mincho', 'MS Mincho', serif"

export function MichiMark({ size = 30 }: { size?: number }) {
  return (
    <svg
      className="michi-mark"
      width={size}
      height={size}
      viewBox="0 0 64 64"
      aria-hidden="true"
      focusable="false"
    >
      <rect x="1.5" y="1.5" width="61" height="61" rx="13" fill="#7E1F1A" />
      <text
        x="32"
        y="33"
        textAnchor="middle"
        dominantBaseline="central"
        fontFamily={KANJI_STACK}
        fontSize="36"
        fontWeight="700"
        fill="#F5F1E8"
      >
        合
      </text>
    </svg>
  )
}

export function BrandLockup({
  markSize = 30,
  withTagline = true,
}: {
  markSize?: number
  withTagline?: boolean
}) {
  return (
    <span className="brand-lockup">
      <MichiMark size={markSize} />
      <span className="brand-text">
        <span className="brand-word">{BRAND_NAME}</span>
        {withTagline ? <span className="brand-tagline">{BRAND_TAGLINE}</span> : null}
      </span>
    </span>
  )
}
