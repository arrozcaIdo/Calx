document.addEventListener("DOMContentLoaded", () => {
    const STORAGE_KEY = "calx-source-code";

    const editor = document.querySelector(
        'textarea[name="code"]'
    );

    const links = document.querySelectorAll(
        "[data-analyzer]"
    );

    const currentMode =
        window.location.pathname === "/syntax"
            ? "syntax"
            : "lexical";

    // Highlight the active analyzer.
    links.forEach(link => {
        const active =
            link.dataset.analyzer === currentMode;

        link.classList.toggle("bg-yellow-400/15", active);
        link.classList.toggle("text-yellow-300", active);
        link.classList.toggle("text-slate-400", !active);

        if (active) {
            link.setAttribute("aria-current", "page");
        }
    });

    if (!editor) return;

    // Restore source code when switching pages.
    const savedCode = sessionStorage.getItem(STORAGE_KEY);

    if (editor.value === "" && savedCode !== null) {
        editor.value = savedCode;
    }

    function saveCode() {
        sessionStorage.setItem(
            STORAGE_KEY,
            editor.value
        );
    }

    // Save whenever the source code changes.
    editor.addEventListener("input", saveCode);

    // Save before analysis.
    editor.form?.addEventListener("submit", saveCode);

    // Save before switching analyzers.
    links.forEach(link => {
        link.addEventListener("click", saveCode);
    });

    // Preserve programmatic changes, including clearing.
    window.addEventListener("pagehide", saveCode);
});