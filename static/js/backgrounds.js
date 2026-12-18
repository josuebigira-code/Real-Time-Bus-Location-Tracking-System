(function () {
    const staticRoot = new URL(document.body.dataset.staticUrl, window.location.href);
    const backgrounds = [
        'KIGALI - RWANDA 🇷🇼 (1).jpg',
        'kigali-public-transport.jpg',
        'Kigali (2).jpg',
        'kigali-city-bus-park.jpg',
        'Kigali convention center (1).jpg',
        'Kigali Convention center.jpg',
        'Kigali, RWANDA 🇷🇼.jpg',
        'Kigali (1).jpg',
        'Scenic Kigali Cityscape & Rolling Green Hills 🏙️🇷🇼 (1).jpg',
        'Rwanda.jpg',
        'Kigali convention.jpg',
        'Kigali (1) - Copy.jpg'
    ].map(filename => new URL(`images/${filename}`, staticRoot).href);
    const pageBackgrounds = {
        '/': backgrounds[0],
        '/tracking/live/': backgrounds[1],
        '/routes/': backgrounds[2],
        '/stops/': backgrounds[3],
        '/journeys/': backgrounds[4],
        '/about/': backgrounds[5],
        '/login/': backgrounds[6],
        '/register/': backgrounds[7],
        '/commuter/': backgrounds[8],
        '/driver/dashboard/': backgrounds[9],
        '/operator-dashboard/': backgrounds[10],
        '/admin-dashboard/': backgrounds[11]
    };
    const layers = [
        document.getElementById('ambient-background-one'),
        document.getElementById('ambient-background-two')
    ];
    const shuffleButton = document.getElementById('background-shuffle');
    if (!layers[0] || !layers[1] || !shuffleButton) return;

    const backgroundsToUse = backgrounds;
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let activeLayer = 0;
    let currentBackground = null;
    let rotationTimer;

    function translateLabel() {
        const label = typeof window.t === 'function'
            ? window.t('Shuffle background')
            : 'Shuffle background';
        shuffleButton.setAttribute('aria-label', label);
        shuffleButton.title = label;
        const text = shuffleButton.querySelector('span');
        if (text) text.textContent = label;
    }

    function showBackground(path) {
        if (!backgroundsToUse.includes(path)) {
            path = backgroundsToUse[0];
        }
        const image = new Image();
        image.onload = function () {
            const nextLayer = 1 - activeLayer;
            layers[nextLayer].style.backgroundImage = `url("${image.src}")`;
            layers[nextLayer].classList.add('is-visible');
            layers[activeLayer].classList.remove('is-visible');
            activeLayer = nextLayer;
            currentBackground = path;
        };
        image.onerror = function () {
            const failedIndex = backgroundsToUse.indexOf(path);
            if (failedIndex !== -1) backgroundsToUse.splice(failedIndex, 1);
            if (backgroundsToUse.length) {
                showBackground(backgroundsToUse[0]);
            }
        };
        image.src = path;
    }

    function rotateBackground() {
        if (backgroundsToUse.length < 2) return;
        const choices = backgroundsToUse.filter(path => path !== currentBackground);
        const nextBackground = choices[Math.floor(Math.random() * choices.length)];
        showBackground(nextBackground);
    }

    const pagePath = window.location.pathname.endsWith('/')
        ? window.location.pathname
        : `${window.location.pathname}/`;
    const initialBackground = pageBackgrounds[pagePath] || backgroundsToUse[
        Array.from(pagePath).reduce((hash, character) => hash + character.charCodeAt(0), 0)
        % backgroundsToUse.length
    ];

    shuffleButton.addEventListener('click', rotateBackground);
    document.addEventListener('busTrackLanguageChanged', translateLabel);
    translateLabel();
    showBackground(initialBackground);

    if (!reducedMotion && backgroundsToUse.length > 1) {
        rotationTimer = window.setInterval(rotateBackground, 25000);
        document.addEventListener('visibilitychange', function () {
            window.clearInterval(rotationTimer);
            if (!document.hidden) {
                rotationTimer = window.setInterval(rotateBackground, 25000);
            }
        });
    }
})();
