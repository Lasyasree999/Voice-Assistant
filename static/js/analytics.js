// functionality included in page or app.js
API.guard();

async function loadAnalytics() {

    const data = await API.get(
        "/api/analytics/dashboard"
    );

    document.getElementById("cards").innerHTML = `

        <div class="card stat-card">
            <div class="stat-icon">✅</div>
            <h2>${data.total_tasks}</h2>
            <p>Total Tasks</p>
        </div>

        <div class="card stat-card">
            <div class="stat-icon">📄</div>
            <h2>${data.total_documents}</h2>
            <p>Documents</p>
        </div>

        <div class="card stat-card">
            <div class="stat-icon">🎤</div>
            <h2>${data.total_voice_commands}</h2>
            <p>Voice Commands</p>
        </div>

        <div class="card stat-card">
            <div class="stat-icon">⚡</div>
            <h2>${data.productivity_score}</h2>
            <p>Productivity</p>
        </div>

    `;
}

loadAnalytics();