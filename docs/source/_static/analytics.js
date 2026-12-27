// Google Analytics, only on the real site, so that a preview of the docs is
// not counted. The pages that play software load this file too, and a visit
// to one of them counts as a play.
if (location.hostname === 'picocomputer.github.io') {
    const id = 'G-J8J08317HG';
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    gtag('js', new Date());
    gtag('config', id, {
        allow_google_signals: false,
        allow_ad_personalization_signals: false,
    });
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + id;
    document.head.append(script);

    // Some pages of the manual are very long, so a page view doesn't say what
    // someone came for. This counts the sections that people go to, from a
    // link on the same page or from anywhere else.
    const section = (hash) => {
        if (hash.length > 1)
            gtag('event', 'view_section', {
                section: location.pathname + hash,
            });
    };
    section(location.hash);
    document.addEventListener('click', (event) => {
        const link = event.target.closest?.('a[href]');
        if (link && link.origin === location.origin &&
            link.pathname === location.pathname)
            section(link.hash);
    }, true);
}
