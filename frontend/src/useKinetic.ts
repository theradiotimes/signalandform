
import { useEffect, type RefObject } from 'react'

type KineticElement = HTMLElement | null

export function useKinetic(
  stageRef: RefObject<HTMLDivElement | null>,
) {
  useEffect(() => {
    const stage = stageRef.current

    if (
      !stage ||
      !('IntersectionObserver' in window)
    ) {
      return
    }

    const reducedMotion = window.matchMedia(
      '(prefers-reduced-motion: reduce)',
    )

    const words: {
      element: KineticElement
      distance: number
    }[] = [
      { element: stage.querySelector('.kinetic-object'), distance: -45 },
      { element: stage.querySelector('.kinetic-signal'), distance: 65 },
      { element: stage.querySelector('.kinetic-memory'), distance: -35 },
      { element: stage.querySelector('.kinetic-form'), distance: 50 },
    ]

    const paths = stage.querySelectorAll<SVGPathElement>(
      '.signal-path',
    )

    let visible = false
    let frame = 0

    function update() {
      frame = 0

      if (!stage || !visible || reducedMotion.matches) return

      const rect = stage.getBoundingClientRect()
      const viewport = window.innerHeight

      const progress = Math.max(
        0,
        Math.min(
          1,
          (viewport - rect.top) / (viewport + rect.height),
        ),
      )

      const offset = progress * 2 - 1

      words.forEach(({ element, distance }) => {
        if (!element) return

        element.style.transform =
          `translate3d(${offset * distance}px, 0, 0)`
      })

      const drawProgress = Math.max(
        0,
        Math.min(1, (progress - 0.15) / 0.7),
      )

      paths.forEach((path, index) => {
        const staggered = Math.max(
          0,
          Math.min(1, drawProgress * 1.5 - index * 0.25),
        )

        path.style.strokeDashoffset =
          String(100 * (1 - staggered))
      })
    }

    function requestUpdate() {
      if (!visible || reducedMotion.matches || frame) return
      frame = requestAnimationFrame(update)
    }

    function onMotionChange() {
      if (reducedMotion.matches) {
        cancelAnimationFrame(frame)
        frame = 0

        words.forEach(({ element }) => {
          element?.style.removeProperty('transform')
        })

        paths.forEach((path) => {
          path.style.removeProperty('stroke-dashoffset')
        })
      } else {
        requestUpdate()
      }
    }

    const observer = new IntersectionObserver(
      ([entry]) => {
        visible = entry.isIntersecting

        if (visible) requestUpdate()
      },
      {
        rootMargin: '100px 0px',
        threshold: 0,
      },
    )

    observer.observe(stage)

    window.addEventListener('scroll', requestUpdate, {
      passive: true,
    })
    window.addEventListener('resize', requestUpdate)
    window.addEventListener('pageshow', requestUpdate)
    reducedMotion.addEventListener('change', onMotionChange)

    return () => {
      observer.disconnect()
      cancelAnimationFrame(frame)

      window.removeEventListener('scroll', requestUpdate)
      window.removeEventListener('resize', requestUpdate)
      window.removeEventListener('pageshow', requestUpdate)
      reducedMotion.removeEventListener('change', onMotionChange)
    }
  }, [stageRef])
}
