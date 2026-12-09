// Marchio originale: ENSO (cerchio del zen) tracciato a pennello, solo SVG inline.
export function EnsoMark({ size = 30 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 120"
      aria-hidden="true"
      focusable="false"
      className="enso-mark"
    >
      <path
        d="M80 17C47 9 17 33 17 63c0 26 20 43 43 43 20 0 37-12 43-30"
        fill="none"
        stroke="currentColor"
        strokeWidth="9"
        strokeLinecap="round"
      />
      <circle cx="60" cy="62" r="7" fill="#B3352C" />
    </svg>
  )
}

export function EnsoDecor({ className = '' }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 120 120"
      aria-hidden="true"
      focusable="false"
      className={`enso-decor ${className}`}
    >
      <path
        d="M80 17C47 9 17 33 17 63c0 26 20 43 43 43 20 0 37-12 43-30"
        fill="none"
        stroke="currentColor"
        strokeWidth="5"
        strokeLinecap="round"
      />
    </svg>
  )
}
