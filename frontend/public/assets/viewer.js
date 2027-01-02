
(() => {
    const dialog = document.querySelector(".image-viewer");
    if (!dialog || typeof dialog.showModal !== "function") return;

    const viewerImage = dialog.querySelector(".image-viewer-image");
    const closeButton = dialog.querySelector(".image-viewer-close");
    const imageButtons = document.querySelectorAll(".exhibit-image-button");

    let lastTrigger = null;

    imageButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const source = button.dataset.image;
            if (!source) return;

            lastTrigger = button;

            viewerImage.src = source;
            viewerImage.alt = button.dataset.alt || "";

            dialog.showModal();
        });
    });

    closeButton.addEventListener("click", () => {
        dialog.close();
    });

    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) {
            dialog.close();
        }
    });

    dialog.addEventListener("close", () => {
        viewerImage.removeAttribute("src");

        if (lastTrigger && lastTrigger.isConnected) {
            lastTrigger.focus({ preventScroll: true });
        }
    });
})();
