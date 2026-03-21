/**
 * dashboard.js — Dashboard Charts and Stats
 */
(function() {
    const token = localStorage.getItem('debate_token');
    if (!token) { window.location.href = '/login'; return; }

    const user = (() => { try { return JSON.parse(localStorage.getItem('debate_user')); } catch(e) { return null; } })();
    if (user?.name) document.getElementById('dashName').textContent = user.name.split(' ')[0];

    const authHeaders = { 'Authorization': `Bearer ${token}` };
    let scoreChart = null;

    async function loadStats() {
        try {
            const res = await fetch('/api/dashboard/stats', { headers: authHeaders });
            const data = await res.json();
            if (!res.ok) { if (res.status === 401) { localStorage.clear(); window.location.href = '/login'; } return; }

            document.getElementById('statDebates').textContent = data.total_debates || 0;
            document.getElementById('statScore').textContent = (data.avg_score || 0) + '/100';
            document.getElementById('statStreak').textContent = data.streak?.current_streak || 0;
            document.getElementById('streakLabel').textContent = 'days in a row';
            document.getElementById('statRank').textContent = data.rank ? '#' + data.rank : 'Unranked';
            document.getElementById('statWins').textContent = data.wins || 0;
            document.getElementById('statLosses').textContent = data.losses || 0;
            document.getElementById('statDraws').textContent = data.draws || 0;
        } catch(e) { console.error(e); }
    }

    async function loadChart() {
        try {
            const res = await fetch('/api/dashboard/score-chart', { headers: authHeaders });
            const data = await res.json();
            const chart_data = data.chart_data || [];
            const labels = chart_data.map((_, i) => `Turn ${i + 1}`);
            const totals = chart_data.map(d => d.total);

            const ctx = document.getElementById('scoreChart')?.getContext('2d');
            if (!ctx) return;
            if (scoreChart) scoreChart.destroy();

            scoreChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels,
                    datasets: [{
                        label: 'Score',
                        data: totals,
                        borderColor: '#6c63ff',
                        backgroundColor: 'rgba(108,99,255,0.12)',
                        borderWidth: 2.5,
                        pointBackgroundColor: '#6c63ff',
                        pointRadius: 4,
                        fill: true,
                        tension: 0.4,
                    }]
                },
                options: {
                    responsive: true,
                    plugins: { legend: { display: false }, tooltip: { backgroundColor: '#1a2332', borderColor: '#6c63ff', borderWidth: 1 } },
                    scales: {
                        x: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8', maxTicksLimit: 8 } },
                        y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' }, min: 0, max: 100 }
                    }
                }
            });

            if (!chart_data.length) {
                const canvas = document.getElementById('scoreChart');
                if (canvas) {
                    const parent = canvas.parentElement;
                    canvas.style.display = 'none';
                    parent.innerHTML += '<div style="text-align:center;padding:60px;color:var(--text-muted);font-size:0.875rem">Complete a debate to see your score history here.</div>';
                }
            }
        } catch(e) { console.error(e); }
    }

    async function loadHistory() {
        try {
            const res = await fetch('/api/dashboard/history', { headers: authHeaders });
            const data = await res.json();
            const history = data.history || [];
            const container = document.getElementById('historyList');
            if (!history.length) {
                container.innerHTML = '<div style="text-align:center;color:var(--text-muted);font-size:0.875rem;padding:30px">No completed debates yet. <a href="/debate/topics" style="color:var(--accent-2)">Start one!</a></div>';
                return;
            }
            const icons = { user: '✅', ai: '❌', draw: '🤝' };
            const colors = { user: 'var(--green)', ai: 'var(--red)', draw: 'var(--cyan)' };
            container.innerHTML = history.map(d => `
                <div style="display:flex;align-items:center;justify-content:space-between;padding:12px 0;border-bottom:1px solid var(--border)">
                    <div style="flex:1;overflow:hidden">
                        <div style="font-size:0.875rem;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${d.topic}</div>
                        <div style="font-size:0.75rem;color:var(--text-muted);margin-top:2px">${d.difficulty} · ${d.category}</div>
                    </div>
                    <div style="display:flex;align-items:center;gap:12px;flex-shrink:0;margin-left:12px">
                        <span style="font-size:0.8rem;font-weight:700;color:${colors[d.winner] || 'var(--text-muted)'}">
                            ${icons[d.winner] || '—'} ${(d.winner||'?').toUpperCase()}
                        </span>
                        <span style="font-size:0.8rem;color:var(--accent-2);font-weight:700">${d.best_score || 0}/100</span>
                    </div>
                </div>`).join('');
        } catch(e) { console.error(e); }
    }

    Promise.all([loadStats(), loadChart(), loadHistory()]);
})();
