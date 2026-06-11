API.guard();

let reminderCache = [];
let alarmSound = null;
let alarmEnabled = false;

/* ---------------- ENABLE MP3 ALARM ---------------- */

function enableAlarmSound() {
    alarmSound = new Audio("/static/audio/alarm.mp3");
    alarmSound.loop = true;
    alarmSound.volume = 1.0;

    // Browser requires audio to be unlocked by a user click
    alarmSound.play()
        .then(() => {
            alarmSound.pause();
            alarmSound.currentTime = 0;
            alarmEnabled = true;
            alert("✅ Alarm sound enabled.");
        })
        .catch((err) => {
            console.error(err);
            alert("Please click again or check if /static/audio/alarm.mp3 exists.");
        });
}

/* ---------------- PLAY / STOP ALARM ---------------- */

function playAlarm() {
    if (!alarmEnabled || !alarmSound) {
        alert("Click 🔊 Enable Alarm Sound first.");
        return;
    }

    alarmSound.currentTime = 0;
    alarmSound.play().catch((err) => {
        console.error(err);
        alert("Alarm sound blocked. Click Enable Alarm Sound again.");
    });
}

function stopAlarm() {
    if (alarmSound) {
        alarmSound.pause();
        alarmSound.currentTime = 0;
    }
}

/* ---------------- SHOW ALARM ---------------- */

function esc(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function dismissActiveAlarm() {
    stopAlarm();
    const overlay = document.getElementById("activeAlarmOverlay");
    if (overlay) {
        overlay.remove();
    }
}

// Make globally accessible
window.dismissActiveAlarm = dismissActiveAlarm;

async function showAlarm(reminder) {
    playAlarm();

    // Create custom alarm overlay modal
    const overlay = document.createElement("div");
    overlay.className = "alarm-overlay";
    overlay.id = "activeAlarmOverlay";
    
    overlay.innerHTML = `
      <div class="alarm-modal">
        <div class="alarm-modal-icon">⏰</div>
        <h2>Reminder Alert</h2>
        <p>${esc(reminder.title)}</p>
        <button class="btn btn-primary btn-lg" style="width: 100%; justify-content: center;" onclick="dismissActiveAlarm()">
          Dismiss Alarm
        </button>
      </div>
    `;
    
    document.body.appendChild(overlay);

    try {
        await API.put(`/api/reminders/${reminder.id}/triggered`, {});
        reminder.status = "triggered";
        await loadReminders();
    } catch (err) {
        console.error("Failed to update reminder status:", err);
    }
}

/* ---------------- NORMALIZE TIME ---------------- */

function normalizeTime(t) {
    if (!t) return "";

    t = t.trim().toUpperCase();

    let match12 = t.match(/^(\d{1,2}):(\d{2})\s*(AM|PM)$/);

    if (match12) {
        let h = parseInt(match12[1]);
        let m = match12[2];
        let ampm = match12[3];

        if (ampm === "PM" && h !== 12) h += 12;
        if (ampm === "AM" && h === 12) h = 0;

        return String(h).padStart(2, "0") + ":" + m;
    }

    let match24 = t.match(/^(\d{1,2}):(\d{2})$/);

    if (match24) {
        return String(parseInt(match24[1])).padStart(2, "0") + ":" + match24[2];
    }

    return t;
}

/* ---------------- LOAD REMINDERS ---------------- */

async function loadReminders() {
    const list = document.getElementById("list");
    list.innerHTML = '<p class="loading-text">Loading reminders</p>';

    try {
        const rows = await API.get("/api/reminders/");
        reminderCache = rows;

        if (!rows.length) {
            list.innerHTML = `
                <div class="card">
                    <p>No reminders yet.</p>
                </div>
            `;
            return;
        }

        list.innerHTML = rows.map(r => `
            <div class="card">
                <h3>🔔 ${r.title}</h3>

                <p><b>Date:</b> ${r.reminder_date || ""}</p>
                <p><b>Time:</b> ${r.reminder_time || ""}</p>

                <span class="pill ${r.status === 'completed' || r.status === 'triggered' ? 'pill-success' : (r.status === 'failed' || r.status === 'cancelled' ? 'pill-danger' : '')}">${r.status}</span>
            </div>
        `).join("");

    } catch (err) {
        console.error(err);

        list.innerHTML = `
            <div class="card">
                Failed to load reminders.
            </div>
        `;
    }
}

/* ---------------- ADD REMINDER ---------------- */

async function addReminder() {
    try {
        await API.post("/api/reminders/", {
            title: document.getElementById("rtitle").value,
            description: "",
            reminder_date: document.getElementById("rdate").value || "today",
            reminder_time: document.getElementById("rtime").value,
            priority: "medium"
        });

        alert("✅ Reminder added. Keep this page open.");
        await loadReminders();

    } catch (err) {
        console.error(err);
        alert("Failed to add reminder.");
    }
}

/* ---------------- CHECK ALARMS ---------------- */

function checkLocalReminderAlarm() {
    const now = new Date();

    const currentTime =
        String(now.getHours()).padStart(2, "0") +
        ":" +
        String(now.getMinutes()).padStart(2, "0");

    reminderCache.forEach(r => {
        if (r.status !== "pending") return;

        const reminderTime = normalizeTime(r.reminder_time);

        if (reminderTime === currentTime && !r._alerted) {
            r._alerted = true;
            showAlarm(r);
        }
    });
}

/* ---------------- INIT ---------------- */

loadReminders();
setInterval(checkLocalReminderAlarm, 5000);