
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
  const imageRef = useRef<HTMLImageElement>(null)
  const closeRef = useRef<HTMLButtonElement>(null)
  const dialogRef = useRef<HTMLDivElement>(null)
  const pointersRef = useRef(
    new Map<number, { x: number; y: number }>(),
  )

    function constrainView(next: View): View {
    const viewport = viewportRef.current
    const image = imageRef.current

    if (!viewport || !image || next.scale <= MIN_SCALE) {
      return {
        scale: next.scale,
        x: 0,
        y: 0,
      }
    }

    const maxX = Math.max(
      0,
      (image.clientWidth * next.scale - viewport.clientWidth) / 2,
    )

    const maxY = Math.max(
      0,
      (image.clientHeight * next.scale - viewport.clientHeight) / 2,
    )

    return {
      ...next,
      x: clamp(next.x, -maxX, maxX),
      y: clamp(next.y, -maxY, maxY),
    }
  }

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
        const focusableElements = Array.from(
          dialogRef.current?.querySelectorAll<HTMLElement>(
            'button:not(:disabled), a[href]',
          ) ?? [],
        )

        const first = focusableElements[0]
        const last = focusableElements[focusableElements.length - 1]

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

        return constrainView({
          scale,
          x: cursorX - (cursorX - previous.x) * ratio,
          y: cursorY - (cursorY - previous.y) * ratio,
        })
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
        : constrainView({ ...previous, scale })
    })
  }

    useEffect(() => {
    const viewport = viewportRef.current

    if (!viewport) return

    const observer = new ResizeObserver(() => {
      setView((previous) => constrainView(previous))
    })

    observer.observe(viewport)

    return () => {
      observer.disconnect()
    }
  }, [])

  function reset() {
    setView({ scale: 1, x: 0, y: 0 })
  }

  function handlePointerDown(event: PointerEvent<HTMLDivElement>) {
    if (event.pointerType === 'mouse' && event.button !== 0) {
      return
    }

    pointersRef.current.set(event.pointerId, {
      x: event.clientX,
      y: event.clientY,
    })

    event.currentTarget.setPointerCapture(event.pointerId)
  }

  function handlePointerMove(event: PointerEvent<HTMLDivElement>) {
    const pointers = pointersRef.current
    const oldPoint = pointers.get(event.pointerId)

    if (!oldPoint) return

    const before = Array.from(pointers.values()).slice(0, 2)

    pointers.set(event.pointerId, {
      x: event.clientX,
      y: event.clientY,
    })

    const after = Array.from(pointers.values()).slice(0, 2)

    if (before.length === 2 && after.length === 2) {
      const oldDistance = Math.hypot(
        before[0].x - before[1].x,
        before[0].y - before[1].y,
      )

      const newDistance = Math.hypot(
        after[0].x - after[1].x,
        after[0].y - after[1].y,
      )

      if (oldDistance === 0) return

      const rect = event.currentTarget.getBoundingClientRect()

      const oldCenterX =
        (before[0].x + before[1].x) / 2 -
        rect.left -
        rect.width / 2

      const oldCenterY =
        (before[0].y + before[1].y) / 2 -
        rect.top -
        rect.height / 2

      const newCenterX =
        (after[0].x + after[1].x) / 2 -
        rect.left -
        rect.width / 2

      const newCenterY =
        (after[0].y + after[1].y) / 2 -
        rect.top -
        rect.height / 2

      setView((previous) => {
        const scale = clamp(
          previous.scale * (newDistance / oldDistance),
          MIN_SCALE,
          MAX_SCALE,
        )

        const ratio = scale / previous.scale

        return constrainView({
          scale,
          x: newCenterX - (oldCenterX - previous.x) * ratio,
          y: newCenterY - (oldCenterY - previous.y) * ratio,
        })
      })

      return
    }

    if (pointers.size === 1) {
      const dx = event.clientX - oldPoint.x
      const dy = event.clientY - oldPoint.y

      setView((previous) =>
        constrainView({
          ...previous,
          x: previous.x + dx,
          y: previous.y + dy,
        }),
      )
    }
  }

  function handlePointerEnd(event: PointerEvent<HTMLDivElement>) {
    pointersRef.current.delete(event.pointerId)
  }
  return (
    <div
      ref={dialogRef}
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
        onLostPointerCapture={handlePointerEnd}
      >
        <img
          ref={imageRef}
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
