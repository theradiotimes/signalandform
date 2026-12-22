
import { useEffect, useRef, useState } from 'react'
import type { PointerEvent } from 'react'
import type { Exhibit } from './archive'
import './ArchiveLightbox.css'

interface Props {
  exhibit: Exhibit
  onClose: () => void
}

interface View {
  scale: number
  x: number
  y: number
}

const MIN_SCALE = 1
const MAX_SCALE = 5
const ZOOM_STEP = 0.4

function clamp(value: number, min: number, max: number) {
  return Math.min(max, Math.max(min, value))
}

export function ArchiveLightbox({ exhibit, onClose }: Props) {
  const [view, setView] = useState<View>({
    scale: 1,
    x: 0,
    y: 0,
  })

  const viewportRef = useRef<HTMLDivElement>(null)
  const closeRef = useRef<HTMLButtonElement>(null)
  const dragRef = useRef<{
    pointerId: number
    x: number
    y: number
  } | null>(null)

  useEffect(() => {
    const previousFocus = document.activeElement as HTMLElement | null
    const previousOverflow = document.body.style.overflow

    document.body.style.overflow = 'hidden'
    closeRef.current?.focus()

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        event.preventDefault()
        onClose()
      }

      if (event.key === 'Tab') {
        const buttons = Array.from(
          document.querySelectorAll<HTMLButtonElement>(
            '.archive-lightbox button:not(:disabled)',
          ),
        )

        const first = buttons[0]
        const last = buttons[buttons.length - 1]

        if (!first || !last) return

        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault()
          last.focus()
        } else if (
          !event.shiftKey &&
          document.activeElement === last
        ) {
          event.preventDefault()
          first.focus()
        }
      }
    }

    document.addEventListener('keydown', handleKeyDown)

    return () => {
      document.body.style.overflow = previousOverflow
      document.removeEventListener('keydown', handleKeyDown)
      previousFocus?.focus()
    }
  }, [onClose])

  useEffect(() => {
    const viewport = viewportRef.current
    if (!viewport) return

    function handleWheel(event: WheelEvent) {
      event.preventDefault()

      if (!viewport) return

      const rect = viewport.getBoundingClientRect()
      const cursorX = event.clientX - rect.left - rect.width / 2
      const cursorY = event.clientY - rect.top - rect.height / 2

      setView((previous) => {
        const delta = event.deltaY < 0 ? 1.15 : 1 / 1.15
        const scale = clamp(
          previous.scale * delta,
          MIN_SCALE,
          MAX_SCALE,
        )

        if (scale === 1) {
          return { scale: 1, x: 0, y: 0 }
        }

        const ratio = scale / previous.scale

        return {
          scale,
          x: cursorX - (cursorX - previous.x) * ratio,
          y: cursorY - (cursorY - previous.y) * ratio,
        }
      })
    }

    viewport.addEventListener('wheel', handleWheel, {
      passive: false,
    })

    return () => {
      viewport.removeEventListener('wheel', handleWheel)
    }
  }, [])

  function zoom(direction: 1 | -1) {
    setView((previous) => {
      const scale = clamp(
        previous.scale + direction * ZOOM_STEP,
        MIN_SCALE,
        MAX_SCALE,
      )

      return scale === 1
        ? { scale: 1, x: 0, y: 0 }
        : { ...previous, scale }
    })
  }

  function reset() {
    setView({ scale: 1, x: 0, y: 0 })
  }

  function handlePointerDown(event: PointerEvent<HTMLDivElement>) {
    if (event.pointerType === 'mouse' && event.button !== 0) {
      return
    }

    if (view.scale <= 1) return

    dragRef.current = {
      pointerId: event.pointerId,
      x: event.clientX,
      y: event.clientY,
    }

    event.currentTarget.setPointerCapture(event.pointerId)
  }

  function handlePointerMove(event: PointerEvent<HTMLDivElement>) {
    const drag = dragRef.current

    if (!drag || drag.pointerId !== event.pointerId) return

    const dx = event.clientX - drag.x
    const dy = event.clientY - drag.y

    dragRef.current = {
      ...drag,
      x: event.clientX,
      y: event.clientY,
    }

    setView((previous) => ({
      ...previous,
      x: previous.x + dx,
      y: previous.y + dy,
    }))
  }

  function handlePointerEnd(event: PointerEvent<HTMLDivElement>) {
    if (dragRef.current?.pointerId === event.pointerId) {
      dragRef.current = null
    }
  }

  return (
    <div
      className="archive-lightbox"
      role="dialog"
      aria-modal="true"
      aria-label={`Photograph: ${exhibit.title}`}
    >
      <div className="archive-lightbox-toolbar">
        <div className="archive-lightbox-heading">
          <span>ARCHIVE / {exhibit.id}</span>
          <strong>{exhibit.title}</strong>
        </div>

        <div className="archive-lightbox-controls">
          <button
            type="button"
            onClick={() => zoom(-1)}
            disabled={view.scale <= MIN_SCALE}
            aria-label="Zoom out"
          >
            −
          </button>

          <span className="archive-lightbox-scale">
            {Math.round(view.scale * 100)}%
          </span>

          <button
            type="button"
            onClick={() => zoom(1)}
            disabled={view.scale >= MAX_SCALE}
            aria-label="Zoom in"
          >
            +
          </button>

          <button type="button" onClick={reset}>
            Reset
          </button>

          <button
            ref={closeRef}
            type="button"
            onClick={onClose}
            aria-label="Close photograph"
          >
            ✕
          </button>
        </div>
      </div>

      <div
        ref={viewportRef}
        className={`archive-lightbox-viewport ${
          view.scale > 1 ? 'is-zoomed' : ''
        }`}
        onPointerDown={handlePointerDown}
        onPointerMove={handlePointerMove}
        onPointerUp={handlePointerEnd}
        onPointerCancel={handlePointerEnd}
      >
        <img
          src={exhibit.image}
          alt={exhibit.alt}
          draggable={false}
          style={{
            transform: `translate3d(${view.x}px, ${view.y}px, 0) scale(${view.scale})`,
          }}
        />
      </div>

      <div className="archive-lightbox-caption">
        <p>{exhibit.credit}</p>

        <div>
          <a
            href={exhibit.source}
            target="_blank"
            rel="noopener noreferrer"
          >
            Original source ↗
          </a>
          <a
            href={exhibit.license_url}
            target="_blank"
            rel="noopener noreferrer"
          >
            {exhibit.license} ↗
          </a>
        </div>
      </div>
    </div>
  )
}
