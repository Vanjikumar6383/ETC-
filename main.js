// State
let trendChart, modalChart;
let lastResultCount = 0;
let activeSection = 'dashboard';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    updateClock();
    setInterval(updateClock, 1000);
    
    initCharts();
    setupNavigation();
    setupModals();
    
    // Start Real Data Fetching
    setInterval(fetchRealTraffic, REFRESH_RATE);
    
    // Initial Boot Sequence
    const bootMessages = [
        ["SecureFlow AI Layer-4 Neural Interceptor online", "info"],
        ["Vetting local interfaces for TShark integration...", "info"],
        ["Kernel-RF established on eth0", "ok"],
        ["Neural-RF baseline confidence set to 98.4%", "ok"],
        ["SOC Monitoring Loop: ACTIVE", "prompt"]
    ];

    bootMessages.forEach((msg, i) => {
        setTimeout(() => addLog(msg[0], msg[1]), i * 500);
    });
});

function initCharts() {
    const ctx = document.getElementById('trendChart').getContext('2d');
    const modalCtx = document.getElementById('modalChart').getContext('2d');
    
    const gradient = ctx.createLinearGradient(0, 0, 0, 300);
    gradient.addColorStop(0, 'rgba(14, 165, 233, 0.4)');
    gradient.addColorStop(1, 'rgba(14, 165, 233, 0)');

    const chartConfig = {
        type: 'line',
        data: {
            labels: Array(25).fill(''),
            datasets: [{
                data: Array(25).fill(0),
                borderColor: '#0ea5e9',
                backgroundColor: gradient,
                fill: true,
                tension: 0.4,
                borderWidth: 2,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { display: false },
                y: {
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#64748b', font: { size: 10 } }
                }
            }
        }
    };

    trendChart = new Chart(ctx, JSON.parse(JSON.stringify(chartConfig)));
    modalChart = new Chart(modalCtx, JSON.parse(JSON.stringify(chartConfig)));
}

function setupNavigation() {
    const navItems = document.querySelectorAll('.sidebar-nav li');
    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const section = item.getAttribute('data-section');
            navItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');
            activeSection = section;
            
            addLog(`Navigation: Switching to ${section.toUpperCase()} context`, "info");
            
            // Simple section toggle simulation
            if(section !== 'dashboard') {
                document.querySelector('.stats-grid').style.opacity = '0.3';
            } else {
                document.querySelector('.stats-grid').style.opacity = '1';
            }
        });
    });
}

function setupModals() {
    const mainGraph = document.getElementById('main-graph-panel');
    const modal = document.getElementById('graph-modal');
    const closeBtn = document.querySelector('.close-modal');

    mainGraph.onclick = () => {
        modal.style.display = 'flex';
        // Sync modal chart data with current trend chart
        modalChart.data.datasets[0].data = [...trendChart.data.datasets[0].data];
        modalChart.update();
    };

    closeBtn.onclick = () => { modal.style.display = 'none'; };
    window.onclick = (e) => { if (e.target == modal) modal.style.display = 'none'; };
}

async function fetchRealTraffic() {
    try {
        const statsRes = await fetch(`${API_URL}/stats`);
        const stats = await statsRes.json();
        
        document.getElementById('total-flows').innerText = stats.total_flows.toLocaleString();
        document.getElementById('threat-count').innerText = stats.threat_count.toLocaleString();

        // Update Charts
        trendChart.data.datasets[0].data.shift();
        trendChart.data.datasets[0].data.push(stats.total_flows);
        trendChart.update('none');

        if (document.getElementById('graph-modal').style.display === 'flex') {
            modalChart.data.datasets[0].data = [...trendChart.data.datasets[0].data];
            modalChart.update('none');
        }

        // Fetch logs
        const trafficRes = await fetch(`${API_URL}/traffic`);
        const traffic = await trafficRes.json();
        
        const body = document.getElementById('traffic-body');
        
        traffic.forEach((item, index) => {
            if (index < 10) { // Only show latest 10 in small view
                const row = document.createElement('tr');
                const color = item.type === 'MALICIOUS' ? 'var(--accent-red)' : 'var(--accent-blue)';
                
                row.innerHTML = `
                    <td style="font-family: var(--font-mono); font-size: 0.75rem;">${item.src}</td>
                    <td style="color: ${color}; font-weight: 700; font-size: 0.75rem;">${item.type}</td>
                    <td style="font-family: var(--font-mono); font-size: 0.7rem;">${item.confidence}</td>
                `;
                body.prepend(row);
                if (body.children.length > 50) body.removeChild(body.lastChild);
            }

            if (item.type === 'MALICIOUS' && index === 0 && traffic.length > lastResultCount) {
                addLog(`CRITICAL: Anomaly detected: ${item.src} [${item.confidence}]`, "err");
            }
        });
        
        lastResultCount = traffic.length;
    } catch (e) {
        if (!window.apiErrorLogged) {
            addLog("Warning: Connectivity loss to Neural core", "err");
            window.apiErrorLogged = true;
        }
    }
}

function addLog(message, type = "info") {
    const container = document.getElementById('terminal-output');
    const line = document.createElement('div');
    line.className = 'term-line';
    
    let pTxt = 'forensics:';
    let pClass = 'prompt';
    
    if (type === 'ok') pTxt = 'system:';
    if (type === 'err') { pTxt = 'threat:'; line.style.color = 'var(--accent-red)'; pClass = ''; }
    if (type === 'prompt') pTxt = '>';

    line.innerHTML = `<span class="${pClass}">${pTxt}</span> <span class="msg">${message}</span>`;
    container.appendChild(line);
    container.scrollTop = container.scrollHeight;
}

