// BugleBoy Web Interface JavaScript

// State
let appState = {
    enabled: true,
    schedule: [],
    sounds: [],
    pendingAction: null
};

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    fetchStatus();
    // Poll every 2 seconds for updates
    setInterval(fetchStatus, 2000);
});

// Fetch current status from API
function fetchStatus() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            updateClock(data.time);
            updateLastChecked(data.last_checked, data.enabled);
            updateToggleButtons(data.enabled);

            // Only update schedule and sounds if they changed
            if (JSON.stringify(data.schedule) !== JSON.stringify(appState.schedule)) {
                appState.schedule = data.schedule;
                renderSchedule(data.schedule);
            }

            if (JSON.stringify(data.sounds) !== JSON.stringify(appState.sounds)) {
                appState.sounds = data.sounds;
                renderSoundButtons(data.sounds);
            }

            appState.enabled = data.enabled;
        })
        .catch(error => {
            console.error('Error fetching status:', error);
        });
}

// Update clock display
function updateClock(time) {
    document.getElementById('clock').textContent = 'Current Time: ' + time;
}

// Update last checked display
function updateLastChecked(lastChecked, enabled) {
    const element = document.getElementById('last-checked');
    element.textContent = 'Last Checked: ' + (lastChecked || '--');

    if (enabled) {
        element.classList.remove('disabled');
    } else {
        element.classList.add('disabled');
    }
}

// Update toggle button states
function updateToggleButtons(enabled) {
    const btnOn = document.getElementById('btn-on');
    const btnOff = document.getElementById('btn-off');

    if (enabled) {
        btnOn.disabled = true;
        btnOff.disabled = false;
    } else {
        btnOn.disabled = false;
        btnOff.disabled = true;
    }
}

// Render schedule list
function renderSchedule(schedule) {
    const container = document.getElementById('schedule-list');
    container.innerHTML = '';

    schedule.forEach(function(item) {
        const div = document.createElement('div');
        div.className = 'schedule-item';
        div.textContent = item.time + ' - ' + item.name + ' (' + item.file + ')';
        container.appendChild(div);
    });
}

// Render sound buttons
function renderSoundButtons(sounds) {
    const container = document.getElementById('sound-buttons');
    container.innerHTML = '';

    sounds.forEach(function(sound) {
        const btn = document.createElement('button');
        btn.className = 'btn btn-sound';
        btn.textContent = 'Play ' + sound;
        btn.onclick = function() { playSound(sound); };
        container.appendChild(btn);
    });
}

// Toggle bugles on/off
function toggleBugles() {
    fetch('/api/toggle', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            appState.enabled = data.enabled;
            updateToggleButtons(data.enabled);
        })
        .catch(error => {
            console.error('Error toggling bugles:', error);
        });
}

// Play a specific sound
function playSound(name) {
    fetch('/api/play/' + encodeURIComponent(name), { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (!data.success) {
                console.error('Error playing sound:', data.error);
            }
        })
        .catch(error => {
            console.error('Error playing sound:', error);
        });
}

// System action (restart/shutdown) with confirmation
function systemAction(action) {
    const messages = {
        'restart': 'Do you want to restart BugleBoy?',
        'shutdown': 'Do you want to power off BugleBoy?'
    };

    appState.pendingAction = action;
    document.getElementById('confirm-message').textContent = messages[action];
    document.getElementById('confirm-dialog').style.display = 'flex';
}

// Confirm system action
function confirmAction() {
    const action = appState.pendingAction;
    document.getElementById('confirm-dialog').style.display = 'none';

    if (action) {
        fetch('/api/system/' + action, { method: 'POST' })
            .then(response => response.json())
            .then(data => {
                console.log(data.message);
            })
            .catch(error => {
                console.error('Error performing system action:', error);
            });
    }

    appState.pendingAction = null;
}

// Cancel system action
function cancelAction() {
    document.getElementById('confirm-dialog').style.display = 'none';
    appState.pendingAction = null;
}
