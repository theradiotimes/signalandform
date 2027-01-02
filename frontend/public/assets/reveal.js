
(() => {
    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );

    const figures = document.querySelectorAll("figure");
    const editorialTitle = document.querySelector(".editorial-title");
    const heroElements = document.querySelectorAll(".hero > *");

    if (
        reducedMotion.matches ||
        !("IntersectionObserver" in window)
    ) {
        return;
    }

    function createObserver(rootMargin) {
        return new IntersectionObserver(
            (entries, observer) => {
                entries.forEach((entry) => {
                    if (!entry.isIntersecting) return;

                    entry.target.classList.add("is-visible");
                    observer.unobserve(entry.target);
                });
            },
            {
                threshold: 0,
                rootMargin,
            }
        );
    }

    // archival photographs
    const photoObserver = createObserver(
        "0px 0px -40px 0px"
    );

    figures.forEach((figure) => {
        figure.classList.add("reveal");
        photoObserver.observe(figure);
    });

    // editorial typo
    const editorialObserver = createObserver(
        "0px 0px -35% 0px"
    );

    if (editorialTitle) {
        editorialTitle.classList.add("reveal");
        editorialObserver.observe(editorialTitle);
    }

    // replay animations after restoring a page from bfcache
    window.addEventListener("pageshow", (event) => {
        if (!event.persisted || reducedMotion.matches) return;

        heroElements.forEach((element) => {
            element.style.animation = "none";
        });

        void document.body.offsetWidth;

        heroElements.forEach((element) => {
            element.style.removeProperty("animation");
        });

        figures.forEach((figure) => {
            photoObserver.unobserve(figure);
            figure.classList.remove("is-visible");
        });

        if (editorialTitle) {
            editorialObserver.unobserve(editorialTitle);
            editorialTitle.classList.remove("is-visible");
        }

        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                figures.forEach((figure) => {
                    photoObserver.observe(figure);
                });

                if (editorialTitle) {
                    editorialObserver.observe(editorialTitle);
                }
            });
        });
    });
})();
