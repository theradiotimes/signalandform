import './App.css'
import { useEffect, useRef, useState } from 'react'
import { useKinetic } from './useKinetic'
import { CollectionsPage } from './CollectionsPage'
import { Link, NavLink, Route, Routes } from 'react-router'
import { ExhibitPage } from './ExhibitPage'


function Header() {
  return (
    <header className="site-header">
      <Link className="brand" to="/">SIGNAL &amp; FORM</Link>
      <nav aria-label="Main navigation">
        <NavLink to="/" end>Home</NavLink>
        <NavLink to="/collections/">Collections</NavLink>
      </nav>
    </header>
  )
}

function Hero() {
  return (
    <section className="hero">
      <div className="eyebrow">
        Independent digital exhibition / Est. 2026
      </div>

      <h1 className="hero-title" aria-label="Technology leaves traces.">
        <span className="hero-title-line" aria-hidden="true">
          <span>Technology</span>
        </span>

        <span className="hero-title-line" aria-hidden="true">
          <span>leaves traces.</span>
        </span>
      </h1>

      <p>
        Behind every digital system is a physical history —
        machines, materials, tools and the people who worked with them.
      </p>

      <a className="text-link" href="/collections/">
        Explore the collections ↗
      </a>
    </section>
  )
}

interface ArchiveDecodeProps {
  text: string
}

function ArchiveDecode({ text }: ArchiveDecodeProps) {
  const elementRef = useRef<HTMLSpanElement>(null)
  const [displayText, setDisplayText] = useState(text)

  useEffect(() => {
    const element = elementRef.current

    if (
      !element ||
      window.matchMedia('(prefers-reduced-motion: reduce)').matches ||
      !('IntersectionObserver' in window)
    ) {
      return
    }

    const characters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    const duration = 700
    let timer: number | undefined

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return

        observer.disconnect()

        const start = performance.now()

        timer = window.setInterval(() => {
          const progress = Math.min(
            (performance.now() - start) / duration,
            1,
          )

          if (progress === 1) {
            setDisplayText(text)
            window.clearInterval(timer)
            return
          }

          const resolvedCount = Math.floor(text.length * progress)

          const nextText = Array.from(text, (character, index) => {
            if (index < resolvedCount || !/[A-Z0-9]/.test(character)) {
              return character
            }

            return characters[
              Math.floor(Math.random() * characters.length)
            ]
          }).join('')

          setDisplayText(nextText)
        }, 50)
      },
      {
        threshold: 0.5,
      },
    )

    observer.observe(element)

    return () => {
      observer.disconnect()
      window.clearInterval(timer)
    }
  }, [text])

  return (
    <span ref={elementRef} className="metadata" aria-label={text}>
      <span aria-hidden="true">{displayText}</span>
    </span>
  )
}

function MaterialTraces() {
  const stageRef = useRef<HTMLDivElement>(null)
  useKinetic(stageRef)
  return (
    <section className="kinetic" aria-label="Material traces">
      <div className="kinetic-meta">
        <span className="eyebrow">01 / Material traces</span>
        <span className="metadata">Scroll to explore</span>
      </div>

      <div ref={stageRef} className="kinetic-stage" aria-hidden="true">
        <svg
          className="signal-lines"
          viewBox="0 0 1000 600"
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          <path
            className="signal-path"
            pathLength="100"
            d="M 40 95 H 590 V 205 H 930"
          />
          <path
            className="signal-path"
            pathLength="100"
            d="M 920 255 H 670 V 360 H 100"
          />
          <path
            className="signal-path"
            pathLength="100"
            d="M 130 405 V 520 H 760 V 565 H 950"
          />
        </svg>
        <span className="kinetic-word kinetic-object">OBJECT</span>
        <span className="kinetic-word kinetic-signal">SIGNAL</span>
        <span className="kinetic-word kinetic-memory">MEMORY</span>
        <span className="kinetic-word kinetic-form">FORM.</span>
      </div>

      <div className="kinetic-footer">
        <ArchiveDecode text="THE PHYSICAL SIDE OF COMPUTING" />
        <ArchiveDecode text="S&F / 001" />
      </div>
    </section>
  )
}

function EditorialStatement() {
  const titleRef = useRef<HTMLHeadingElement>(null)

  useEffect(() => {
    const title = titleRef.current
    if (!title) return

    const reducedMotion = window.matchMedia(
      '(prefers-reduced-motion: reduce)',
    )

    if (
      reducedMotion.matches ||
      !('IntersectionObserver' in window)
    ) {
      return
    }

    title.classList.add('reveal')

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return

        title.classList.add('is-visible')
        observer.disconnect()
      },
      {
        threshold: 0,
        rootMargin: '0px 0px -35% 0px',
      },
    )

    observer.observe(title)

    return () => {
      observer.disconnect()
      title.classList.remove('reveal', 'is-visible')
    }
  }, [])
  return (
    <section
      className="editorial-reveal"
      aria-labelledby="editorial-title"
    >
      <div className="editorial-heading">
        <span className="eyebrow">02 / The material world</span>
        <span className="metadata">S&amp;F — Statement</span>
      </div>

      <h2 ref={titleRef} id="editorial-title" className="editorial-title">
        <span className="editorial-line">A machine</span>
        <span className="editorial-line editorial-muted">is never</span>
        <span className="editorial-line">
          just an <em>idea.</em>
        </span>
      </h2>

      <div className="editorial-bottom">
        <div className="editorial-description">
          <span className="editorial-rule" />
          <p>
            It has weight. It takes space. It wears out.
            Its history survives in objects, photographs
            and records.
          </p>
        </div>
      </div>

      <div className="metadata editorial-index">
        MATERIAL HISTORY / 001
      </div>
    </section>
  )
}

function ArchiveEntrance() {
  const sectionRef = useRef<HTMLElement>(null)

  useEffect(() => {
    const section = sectionRef.current

    if (
      !section ||
      !window.matchMedia('(hover: none)').matches ||
      window.matchMedia('(prefers-reduced-motion: reduce)').matches ||
      !('IntersectionObserver' in window)
    ) {
      return
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return

        section.classList.add('is-visible')
        observer.disconnect()
      },
      {
        threshold: 0.2,
      },
    )

    observer.observe(section)

    return () => observer.disconnect()
  }, [])

  return (
    <section
      ref={sectionRef}
      className="archive-entrance"
      aria-labelledby="archive-title"
    >
      <a className="archive-entrance-link" href="/collections/">
        <div className="archive-entrance-meta">
          <span className="eyebrow">03 / The archive</span>
          <span className="metadata">Open collection / 2026</span>
        </div>

        <div className="archive-entrance-content">
          <div className="archive-entrance-heading">
            <h2 id="archive-title">
              ENTER THE<br />
              <span>ARCHIVE.</span>
            </h2>

            <span className="archive-entrance-arrow" aria-hidden="true">
              ↗
            </span>
          </div>

          <div className="archive-entrance-description">
            <p>
              Explore the objects, machines and photographs
              that document the physical history of computing.
            </p>

            <span className="archive-entrance-action">
              View collections <span aria-hidden="true">→</span>
            </span>
          </div>
        </div>

        <div className="archive-entrance-footer">
          <span className="metadata">SIGNAL &amp; FORM</span>
          <span className="metadata">ACCESS / 001</span>
        </div>
      </a>
    </section>
  )
}

function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-main">
        <div className="footer-identity">
          <strong>SIGNAL &amp; FORM</strong>
          <span>Independent digital archive.</span>
          <span>Est. 2026</span>
        </div>

        <div className="footer-contact">
          <span className="metadata">Design &amp; development</span>
          <span>theradiotimes</span>
          <div className="footer-links">
            <a href="https://github.com/theradiotimes">
              GitHub ↗
            </a>
            <a href="https://t.me/theradiotimes">
              Telegram ↗
            </a>
          </div>
        </div>
      </div>

      <div className="footer-note">
        An independent, non-commercial project.
        All photographs retain their respective licenses.
      </div>
    </footer>
  )
}


function HomePage() {
  return (
    <>
      <Hero />
      <MaterialTraces />
      <EditorialStatement />
      <ArchiveEntrance />
    </>
  )
}

export default function App() {
  return (
    <>
      <Header />

      <main className="container">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route
            path="/collections/"
            element={<CollectionsPage />}
          />
          <Route
            path="/collections/:slug/"
            element={<ExhibitPage />}
          />
          <Route
            path="*"
            element={
              <section className="hero">
                <h1>Page not found.</h1>
                <Link className="text-link" to="/">
                  ← Back to index
                </Link>
              </section>
            }
          />
        </Routes>
      </main>

      <Footer />
    </>
  )
}

