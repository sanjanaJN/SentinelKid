const backendInput = document.getElementById('backend-url');
const codeInput = document.getElementById('pairing-code');
const msgBox = document.getElementById('msg-box');

chrome.runtime.sendMessage({ type: 'GET_STATUS' }, (state) => {
  if (!state) return;
  if (state.backendUrl) backendInput.value = state.backendUrl;
  if (state.deviceToken && state.childName) {
    msgBox.style.color = 'var(--sk-status-active)';
    msgBox.textContent = `Currently paired to child profile: ${state.childName}`;
  }
});

document.getElementById('btn-pair').addEventListener('click', () => {
  const pairingCode = codeInput.value.trim();
  const backendUrl = backendInput.value.trim();
  if (!pairingCode) {
    msgBox.style.color = 'var(--sk-status-offline)';
    msgBox.textContent = 'Enter the 6-character code generated in the Parent Dashboard.';
    return;
  }
  msgBox.style.color = 'var(--sk-ink-secondary)';
  msgBox.textContent = 'Pairing browser...';

  chrome.runtime.sendMessage({ type: 'PAIR_DEVICE', backendUrl, pairingCode }, (res) => {
    if (!res || !res.ok) {
      msgBox.style.color = 'var(--sk-status-offline)';
      msgBox.textContent = res?.error || 'Pairing failed. Check backend URL and code.';
      return;
    }
    msgBox.style.color = 'var(--sk-status-active)';
    msgBox.textContent = `Paired successfully to ${res.data.child_name}. Heartbeat active.`;
    codeInput.value = '';
  });
});

document.getElementById('btn-unpair').addEventListener('click', () => {
  chrome.runtime.sendMessage({ type: 'UNPAIR' }, () => {
    msgBox.style.color = 'var(--sk-status-limited)';
    msgBox.textContent = 'Device unpaired. Extension protection is now offline.';
  });
});
