// The tiles of the arcade, and of the home page. ext.py writes them in order
// of title, and loads this script right after them, so they are in their
// final order before the browser first draws them.
(() => {
    const HOURS = 18;

    // The shuffle and the choice of sorting last for a day out, not for good:
    // the same order on every visit today, and a new one tomorrow.
    function remember() {
        let saved = null;
        try {
            saved = JSON.parse(localStorage.getItem('arcade'));
        } catch { /* blocked, or not ours */ }
        if (!saved || !(saved.expires > Date.now())) {
            saved = {
                seed: Math.floor(Math.random() * 2 ** 32),
                sort: 'shuffle',
                expires: Date.now() + HOURS * 60 * 60 * 1000,
            };
            store(saved);
        }
        return saved;
    }

    function store(value) {
        try {
            localStorage.setItem('arcade', JSON.stringify(value));
        } catch { /* blocked: the order lasts until a reload */ }
    }

    // Each program gets its own number from the seed, so a new program slots
    // in without moving the others. This is FNV-1a with a final mix.
    function number(seed, text) {
        let hash = (2166136261 ^ seed) >>> 0;
        for (const char of text)
            hash = Math.imul(hash ^ char.codePointAt(0), 16777619) >>> 0;
        hash = Math.imul(hash ^ (hash >>> 16), 0x45d9f3b) >>> 0;
        hash = Math.imul(hash ^ (hash >>> 16), 0x45d9f3b) >>> 0;
        return (hash ^ (hash >>> 16)) >>> 0;
    }

    const saved = remember();
    const byTitle = (a, b) => a.dataset.title.localeCompare(b.dataset.title);
    const orders = {
        shuffle: (a, b) => number(saved.seed, a.dataset.id) -
            number(saved.seed, b.dataset.id),
        updated: (a, b) => b.dataset.updated.localeCompare(a.dataset.updated) ||
            byTitle(a, b),
        title: byTitle,
    };

    function sort(parent, order) {
        parent.append(...[...parent.querySelectorAll('.arcade-tile')]
            .sort(orders[order]));
    }

    const tabs = new Map();     // open tabs that can't be found by name

    // A program that is already open is brought to the front instead of being
    // started again. The tab is found by its name, and opening '' in it
    // leaves what it shows alone.
    function play(event) {
        const link = event.currentTarget;
        const id = link.closest('.arcade-tile').dataset.id;
        const external = link.origin !== location.origin;
        const count = () => external &&
            window.gtag?.('event', 'play_external', { program: id });
        if (event.button === 1 || (event.button === 0 && (event.metaKey ||
            event.ctrlKey || event.shiftKey || event.altKey)))
            count();
        if (event.type !== 'click' || event.button !== 0 || event.metaKey ||
            event.ctrlKey || event.shiftKey || event.altKey)
            return;
        event.preventDefault();
        if (external) {
            // Another site must not have a way back to this tab, so the new
            // tab forgets who opened it. Then it can't be found by its name,
            // but this page still knows it.
            let tab = tabs.get(id);
            if (!tab || tab.closed) {
                tab = window.open('', '_blank');
                if (!tab) {
                    location.href = link.href;
                    return;
                }
                tab.opener = null;
                tab.location.replace(link.href);
                tabs.set(id, tab);
                count();
            }
            tab.focus();
            return;
        }
        let tab = tabs.get(link.target);
        if (!tab || tab.closed)
            tab = window.open('', link.target);
        if (!tab) {
            location.href = link.href;
            return;
        }
        try {
            if (tab.location.origin !== link.origin ||
                tab.location.pathname.replace(/index\.html$/, '') !==
                link.pathname)
                tab.location.replace(link.href);
        } catch {
            // It went to another site, and the browser may not let this page
            // move it, so the program gets a new tab.
            tab = window.open(link.href, '_blank') ?? tab;
            tabs.set(link.target, tab);
        }
        tab.focus();
    }

    for (const link of document.querySelectorAll('.arcade-play'))
        for (const type of ['click', 'auxclick'])
            link.addEventListener(type, play);
    for (const link of document.querySelectorAll('.arcade-rom'))
        link.addEventListener('click', () => {
            const id = link.closest('.arcade-tile').dataset.id;
            window.gtag?.('event', 'download_rom', { program: id });
        });

    const featured = document.querySelector('.arcade-featured');
    if (featured) {
        sort(featured, 'shuffle');
        return;
    }

    const arcade = document.querySelector('.arcade');
    const grid = arcade.querySelector('.arcade-grid');
    const sorting = arcade.querySelector('.arcade-sort');
    const author = arcade.querySelector('.arcade-author');

    function filter() {
        for (const tile of grid.children)
            tile.hidden = author.value !== '' &&
                !JSON.parse(tile.dataset.authors).includes(author.value);
        // Back to the first tile, if the bar is stuck over the middle.
        const top = grid.getBoundingClientRect().top;
        if (top < 0)
            arcade.scrollIntoView({ block: 'start' });
    }

    if (!(saved.sort in orders))
        saved.sort = 'shuffle';
    sorting.value = saved.sort;
    sort(grid, saved.sort);
    sorting.addEventListener('change', () => {
        saved.sort = sorting.value;
        store(saved);
        sort(grid, saved.sort);
    });
    author.addEventListener('change', filter);
    grid.addEventListener('click', (event) => {
        const name = event.target.closest('button[data-author]');
        if (name) {
            author.value = name.dataset.author;
            filter();
        }
    });
})();
