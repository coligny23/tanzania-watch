fetch('/api/yearly-stats/')
    .then(response => response.json())
    .then(data => {
        const killingsData = data.extrajudicial_killing || {};
        const nbsData = killingsData.nbs_police || [];
        const twData = killingsData.tanzania_watch || [];

        nbsData.sort((a, b) => a.year - b.year);
        twData.sort((a, b) => a.year - b.year);

        const allYears = [...new Set([...nbsData.map(d => d.year), ...twData.map(d => d.year)])].sort();

        const nbsSeries = allYears.map(year => {
            const match = nbsData.find(d => d.year === year);
            return match ? match.count : null;
        });

        const twSeries = allYears.map(year => {
            const match = twData.find(d => d.year === year);
            return match ? match.count : null;
        });

        const chart = new Chart(document.getElementById('trendsChart'), {
            type: 'line',
            data: {
                labels: allYears,
                datasets: [
                    {
                        label: 'NBS / Police (Official)',
                        data: nbsSeries,
                        borderColor: '#4a7fff',
                        backgroundColor: 'rgba(74, 127, 255, 0.1)',
                        spanGaps: true,
                        tension: 0.2
                    },
                    {
                        label: 'Tanzania Watch (Documented)',
                        data: twSeries,
                        borderColor: '#e74c3c',
                        backgroundColor: 'rgba(231, 76, 60, 0.1)',
                        spanGaps: true,
                        tension: 0.2,
                        pointRadius: 6
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { labels: { color: '#e8eaf2' } }
                },
                scales: {
                    x: { ticks: { color: '#8b90a8' }, grid: { color: '#2a3050' } },
                    y: { ticks: { color: '#8b90a8' }, grid: { color: '#2a3050' }, beginAtZero: true }
                }
            }
        });
        addPulsingMarker(chart, twSeries, allYears);
    })
    .catch(error => console.error('Error loading trends:', error));

function addPulsingMarker(chart, twSeries, allYears) {
    const pointIndex = twSeries.findIndex(v => v !== null && v !== undefined);
    if (pointIndex === -1) return;

    const canvas = chart.canvas;
    const container = canvas.parentElement;
    container.style.position = 'relative';

    const marker = document.createElement('div');
    marker.className = 'pulse-marker';
    container.appendChild(marker);

    const label = document.createElement('div');
    label.className = 'pulse-label';
    label.textContent = `${allYears[pointIndex]}: Documented spike`;
    container.appendChild(label);

    function positionMarker() {
        const meta = chart.getDatasetMeta(1); // dataset index 1 = Tanzania Watch
        const point = meta.data[pointIndex];
        if (!point) return;

        // Use actual on-screen positions so padding/borders/layout shifts
        // between the canvas and its container are accounted for exactly.
        const canvasRect = canvas.getBoundingClientRect();
        const containerRect = container.getBoundingClientRect();
        const offsetX = canvasRect.left - containerRect.left;
        const offsetY = canvasRect.top - containerRect.top;

        const x = offsetX + point.x;
        const y = offsetY + point.y;

        marker.style.left = `${x}px`;
        marker.style.top = `${y}px`;

        label.style.left = `${x}px`;
        label.style.top = `${y - 34}px`;
    }

    // Reposition once now, and again once Chart.js's entrance animation
    // finishes (the point can still be moving into place at this moment).
    positionMarker();
    setTimeout(positionMarker, 1000);

    window.addEventListener('resize', positionMarker);
}