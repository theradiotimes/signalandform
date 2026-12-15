
(() => {
    const figures = document.querySelectorAll("figure");

    if (
        !figures.length ||
        !("IntersectionObserver" in window) ||
        window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
        return;
    }

    const observer = new IntersectionObserver(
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
})();
