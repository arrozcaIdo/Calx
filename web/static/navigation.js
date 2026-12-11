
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

    document.querySelectorAll("[data-clear-source]").forEach(link => {
        link.addEventListener("click", () => {
            editor.value = "";
            sessionStorage.removeItem(STORAGE_KEY);
        });
    });

    // Preserve programmatic changes, including clearing.
    window.addEventListener("pagehide", saveCode);
});

document.addEventListener("DOMContentLoaded", () => {
    const editor = document.querySelector(
        'textarea[name="code"]'
    );

    const gutter = document.querySelector(
        ".line-numbers"
    );

    if (!editor || !gutter) return;

    const container = editor.closest(".calx-editor");

    let errorLines = new Set(
        JSON.parse(container.dataset.errorLines || "[]")
    );

    const overlay = document.createElement("div");

    overlay.className = "calx-error-overlay";
    overlay.setAttribute("aria-hidden", "true");

    container.prepend(overlay);

    function syncScroll() {
        gutter.scrollTop = editor.scrollTop;

        overlay.replaceChildren();

        const style = getComputedStyle(editor);
        const height = parseFloat(style.lineHeight);
        const padding = parseFloat(style.paddingTop);

        for (const line of errorLines) {
            if (
                line < 1 ||
                line > editor.value.split("\n").length
            ) continue;

            const band = document.createElement("div");

            band.className = "calx-error-band";

            band.style.top = `${
                padding +
                (line - 1) * height -
                editor.scrollTop
            }px`;

            overlay.appendChild(band);
        }
    }

    function updateLineNumbers() {
        const lineCount = editor.value.split("\n").length;

        gutter.replaceChildren();

        for (let i = 1; i <= lineCount; i++) {
            const number = document.createElement("span");

            number.className = "line-number";
            number.textContent = i;

            number.classList.toggle(
                "error-line",
                errorLines.has(i)
            );

            gutter.appendChild(number);
        }

        syncScroll();
    }

    // Remove outdated error highlights when editing.
    editor.addEventListener("input", () => {
        errorLines.clear();
        updateLineNumbers();
    });

    editor.addEventListener(
        "scroll",
        syncScroll
    );

    editor.addEventListener(
        "keyup",
        updateLineNumbers
    );

    window.addEventListener(
        "pageshow",
        updateLineNumbers
    );

    updateLineNumbers();
});

document.addEventListener("DOMContentLoaded", () => {
    const editor = document.querySelector(
        'textarea[name="code"]'
    );

    const cursorPosition = document.getElementById(
        "cursor-position"
    );

    const sourceLines = document.getElementById(
        "source-lines"
    );

    const sourceCharacters = document.getElementById(
        "source-characters"
    );

    if (!editor) return;

    function updateEditorStatus() {
        const source = editor.value;
        const cursor = editor.selectionStart;

        const beforeCursor = source.slice(0, cursor);
        const cursorLines = beforeCursor.split("\n");

        const line = cursorLines.length;

        const column =
            cursorLines[cursorLines.length - 1].length + 1;

        const totalLines = source.split("\n").length;

        if (cursorPosition) {
            cursorPosition.textContent =
                `Ln ${line}, Col ${column}`;
        }

        if (sourceLines) {
            sourceLines.textContent =
                `${totalLines} ${totalLines === 1 ? "line" : "lines"}`;
        }

        if (sourceCharacters) {
            sourceCharacters.textContent =
                `${source.length} chars`;
        }
    }

    ["input", "click", "keyup", "select", "focus"].forEach(
        event => {
            editor.addEventListener(
                event,
                updateEditorStatus
            );
        }
    );

    window.addEventListener(
        "pageshow",
        updateEditorStatus
    );

    updateEditorStatus();
});

document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("copy-output");
    const output = document.getElementById("analyzer-output");

    if (!button || !output) return;

    button.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(
                output.innerText
            );

            button.textContent = "Copied!";
        } catch (error) {
            button.textContent = "Failed";
        }

        setTimeout(() => {
            button.textContent = "Copy";
        }, 1500);
    });
});
