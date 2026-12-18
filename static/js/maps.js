window.busTrackAddMapTiles = function (map) {
    const tiles = L.tileLayer(
        'https://tile.openstreetmap.de/{z}/{x}/{y}.png',
        {
            maxZoom: 19,
            attribution: '&copy; OpenStreetMap contributors &middot; Tiles by OpenStreetMap Deutschland'
        }
    );
    const notice = document.createElement('div');
    notice.className = 'map-tile-notice';
    notice.setAttribute('role', 'status');
    notice.textContent = 'Map tiles are temporarily unavailable. Stop and route records may still be shown.';
    notice.hidden = true;
    map.getContainer().appendChild(notice);

    let consecutiveFailures = 0;
    tiles.on('tileerror', function () {
        consecutiveFailures += 1;
        if (consecutiveFailures >= 3) notice.hidden = false;
    });
    tiles.on('tileload', function () {
        consecutiveFailures = 0;
        notice.hidden = true;
    });
    tiles.addTo(map);
    return tiles;
};
