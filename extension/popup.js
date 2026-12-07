function renderState(data) {
  const pill = document.getElementById('status-pill');
  const childEl = document.getElementById('child-name');
  const hbEl = document.getElementById('last-heartbeat');
  const decEl = document.getElementById('last-decision');
  const errEl = document.getElementById('error-box');

  const state = data.protectionState || 'offline';
  pill.className = 'sk-status-pill';
  if (state === 'active') {
    pill.classList.add('sk-status-active');
    pill.textContent = 'Protection Active';
  } else if (state === 'limited') {
    pill.classList.add('sk-status-limited');
    pill.textContent = 'Monitoring Limited';
  } else {
    pill.classList.add('sk-status-offline');
    pill.textContent = 'Protection Offline';
  }

  childEl.textContent = data.childName ? `${data.childName}` : 'Not paired yet';
  hbEl.textContent = data.lastHeartbeat ? new Date(data.lastHeartbeat).toLocaleString() : 'No heartbeat sent';

  if (data.lastDecision) {
    const d = data.lastDecision;
    decEl.textContent = `${d.action.toUpperCase()} (${d.risk_level}) - ${d.explanation}`;
  } else {
    decEl.textContent = 'Waiting for YouTube playback';
  }

  if (data.lastError) {
    errEl.style.display = 'block';
    errEl.textContent = data.lastError;
  } else {
    errEl.style.display = 'none';
  }
}

function refresh() {
  chrome.runtime.sendMessage({ type: 'GET_STATUS' }, (res) => {
    if (res) renderState(res);
  });
}

document.getElementById('btn-sync').addEventListener('click', () => {
  chrome.runtime.sendMessage({ type: 'FORCE_HEARTBEAT' }, () => refresh());
});

document.getElementById('btn-options').addEventListener('click', () => {
  chrome.runtime.openOptionsPage();
});

refresh();
