
(() => {
    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    const figures = document.querySelectorAll("figure");
    const heroElements = document.querySelectorAll(".hero > *");

    let observer = null;

    if (
        !reducedMotion.matches &&
        "IntersectionObserver" in window
    ) {
        observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) {
                        return;
                    }

                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                });
            },
            {
                threshold: 0.1,
                rootMargin: "0px 0px -40px 0px",
            }
        );

        figures.forEach((figure) => {
            figure.classList.add("reveal");
            observer.observe(figure);
        });
    }

    window.addEventListener("pageshow", (event) => {
        if (!event.persisted || reducedMotion.matches) {
            return;
        }

        // Restart introductory animations.
        heroElements.forEach((element) => {
            element.style.animation = "none";
        });

        // Force a style recalculation.
        void document.body.offsetWidth;

        heroElements.forEach((element) => {
            element.style.removeProperty("animation");
        });

        // Restart photograph reveals.
        if (observer) {
            figures.forEach((figure) => {
                observer.unobserve(figure);
                figure.classList.remove("is-visible");
            });

            requestAnimationFrame(() => {
                requestAnimationFrame(() => {
                    figures.forEach((figure) => {
                        observer.observe(figure);
                    });
                });
            });
        }
    });
})();
