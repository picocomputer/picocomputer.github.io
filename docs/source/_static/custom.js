// A long example opens at its first lines, so it doesn't bury the prose
// around it. Diagrams are text blocks and always show whole.
document.addEventListener('DOMContentLoaded', () => {
    const selector = 'div[class^="highlight-"]:not(.highlight-text) > .highlight > pre';
    for (const pre of document.querySelectorAll(selector)) {
        const lines = pre.textContent.split('\n').length - 1;
        if (lines <= 30)
            continue;
        const block = pre.parentElement;
        const button = document.createElement('button');
        button.className = 'expand';
        button.textContent = `Show all ${lines} lines`;
        button.addEventListener('click', () => {
            block.classList.remove('collapsed');
            button.remove();
        });
        block.classList.add('collapsed');
        block.append(button);
    }
});

// A link to a place on the same page scrolls there in a third of a
// second, however far it is. The browser's own smooth scrolling takes
// up to two seconds on a long page (custom.css turns it off).
document.addEventListener('click', (event) => {
    if (event.defaultPrevented || event.button !== 0 ||
        event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)
        return;
    const link = event.target.closest('a[href]');
    if (!link || link.target || !link.hash ||
        link.origin !== location.origin ||
        link.pathname !== location.pathname ||
        link.search !== location.search)
        return;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches)
        return;
    const from = window.scrollY;
    event.preventDefault();
    location.hash = link.hash;          // the browser jumps there at once
    const to = window.scrollY;
    if (to === from)
        return;
    window.scrollTo(0, from);
    const start = performance.now();
    const step = (now) => {
        const t = Math.min((now - start) / 333, 1);
        window.scrollTo(0, from + (to - from) * (1 - (1 - t) ** 3));
        if (t < 1)
            requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
});
