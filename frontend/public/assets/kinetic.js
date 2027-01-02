(() => {
    const stage = document.querySelector(".kinetic-stage");

    if (!stage || !("IntersectionObserver" in window)) return;

    const motion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    const words = [
        [".kinetic-object", -45],
        [".kinetic-signal", 65],
        [".kinetic-memory", -35],
        [".kinetic-form", 50],
    ].map(([selector, distance]) => ({
        element: stage.querySelector(selector),
        distance,
    }));

    const paths = stage.querySelectorAll(".signal-path");

    let visible = false;
    let scheduled = false;

    function update() {
        scheduled = false;

        if (!visible || motion.matches) return;

        const rect = stage.getBoundingClientRect();
        const viewport = window.innerHeight;

        const progress = Math.max(
            0,
            Math.min(
                1,
                (viewport - rect.top) / (viewport + rect.height)
            )
        );

        const offset = progress * 2 - 1;

        // Move the typography.
        words.forEach(({ element, distance }) => {
            if (!element) return;

            element.style.transform =
                `translate3d(${offset * distance}px, 0, 0)`;
        });

        // Draw the signal traces.
        const drawProgress = Math.max(
            0,
            Math.min(1, (progress - 0.15) / 0.7)
        );

        paths.forEach((path, index) => {
            const staggered = Math.max(
                0,
                Math.min(1, drawProgress * 1.5 - index * 0.25)
            );

            path.style.strokeDashoffset = 100 * (1 - staggered);
        });
    }

    function requestUpdate() {
        if (!visible || motion.matches || scheduled) return;

        scheduled = true;
        requestAnimationFrame(update);
    }

    const observer = new IntersectionObserver(
        ([entry]) => {
            visible = entry.isIntersecting;

            if (visible) requestUpdate();
        },
        {
            rootMargin: "100px 0px",
            threshold: 0,
        }
    );

    observer.observe(stage);

    window.addEventListener("scroll", requestUpdate, {
        passive: true,
    });

    window.addEventListener("resize", requestUpdate);
    window.addEventListener("pageshow", requestUpdate);

    motion.addEventListener("change", () => {
        if (motion.matches) {
            words.forEach(({ element }) => {
                element?.style.removeProperty("transform");
            });

            paths.forEach((path) => {
                path.style.removeProperty("stroke-dashoffset");
            });
        } else {
            requestUpdate();
        }
    });
})();