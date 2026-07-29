// Center the map roughly on Tanzania
const map = L.map('map', { zoomControl: false }).setView([-6.369, 34.888], 6);
L.control.zoom({ position: 'topright' }).addTo(map);

// Base map tiles
L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
    subdomains: 'abcd',
    maxZoom: 19
}).addTo(map);

// Color mapping per category
const categoryColors = {
    accident: '#f39c12',
    security: '#e74c3c',
    protest: '#9b59b6',
    natural_disaster: '#3498db',
    health: '#1abc9c',
    other: '#7f8c8d'
};

// Custom colored circle marker instead of default Leaflet pin
function createMarker(event) {
    const color = categoryColors[event.category] || categoryColors.other;

    return L.circleMarker([event.latitude, event.longitude], {
        radius: 8,
        fillColor: color,
        color: '#fff',
        weight: 2,
        opacity: 1,
        fillOpacity: 0.9
    });
}

// Build readable popup content
function createPopupContent(event) {
    const sourceLink = event.source_url
        ? `<a href="${event.source_url}" target="_blank" rel="noopener">Source</a>`
        : '';
    
    const secondarySourceLink = event.secondary_source_url
        ? ` &middot; <a href="${event.secondary_source_url}" target="_blank" rel="noopener">Additional source</a>`
        : '';

    return `
        <div class="popup-content">
            <h3>${event.title}</h3>
            <span class="popup-category">${event.category_display}</span>
            <p>${event.description || ''}</p>
            <p class="popup-meta">${event.region_name} &middot; ${event.date_occurred}</p>
            ${sourceLink}
        </div>
    `;
}


// Track current filter state
const filters = { category: '', region: '' };
let markers = [];

function buildQueryString() {
    const params = new URLSearchParams();
    if (filters.category) params.append('category', filters.category);
    if (filters.region) params.append('region', filters.region);
    return params.toString();
}

function loadEvents() {
    // Clear existing markers before reloading
    markers.forEach(m => map.removeLayer(m));
    markers = [];

    const query = buildQueryString();
    fetch(`/api/events/?${query}`)
        .then(response => response.json())
        .then(data => {
            const events = data.results || data;
            events.forEach(event => {
                const marker = createMarker(event)
                    .addTo(map)
                    .bindPopup(createPopupContent(event));
                markers.push(marker);
            });
        })
        .catch(error => console.error('Error fetching events:', error));
}

// Wire up filter dropdowns
document.getElementById('category-filter').addEventListener('change', (e) => {
    filters.category = e.target.value;
    loadEvents();
    loadStats();
});

document.getElementById('region-filter').addEventListener('change', (e) => {
    filters.region = e.target.value;
    loadEvents();
    loadStats();
});

// Populate region dropdown dynamically from the API
fetch('/api/regions/')
    .then(response => response.json())
    .then(data => {
        const regions = data.results || data;
        const select = document.getElementById('region-filter');
        regions.sort((a, b) => a.name.localeCompare(b.name));
        regions.forEach(region => {
            const option = document.createElement('option');
            option.value = region.id;
            option.textContent = region.name;
            select.appendChild(option);
        });
    });

loadEvents();

const casualtyLabels = {
    killed: 'Killed',
    missing: 'Missing / Disappeared',
    wounded: 'Wounded',
    abducted: 'Abducted'
};

function loadStats() {
    const query = buildQueryString();

    const heading = document.getElementById('stats-heading');
    const regionSelect = document.getElementById('region-filter');
    const regionName = regionSelect.options[regionSelect.selectedIndex]?.text;
    heading.textContent = (filters.region && regionName && regionName !== 'All Regions')
        ? regionName
        : 'Overview';

    fetch(`/api/stats/?${query}`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('stat-total').textContent = data.total_events;

            const container = document.getElementById('casualty-stats');
            container.innerHTML = '';

            if (data.by_casualty_status.length === 0) {
                container.innerHTML = '<p style="color: var(--text-secondary); font-size: 12px; margin-top: 8px;">No casualty data recorded yet.</p>';
                return;
            }

            data.by_casualty_status.forEach(item => {
                const label = casualtyLabels[item.casualty_status] || item.casualty_status;
                const row = document.createElement('div');
                row.className = 'stat-row';
                row.innerHTML = `<span>${label}</span><span class="stat-count">${item.count}</span>`;
                container.appendChild(row);
            });
        })
        .catch(error => console.error('Error fetching stats:', error));
}

loadStats();