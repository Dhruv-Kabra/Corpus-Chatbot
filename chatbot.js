// ── DOM references ────────────────────────────────────────────
const messagesDiv = document.getElementById('messages');
const userInput   = document.getElementById('userInput');
const sendBtn     = document.getElementById('sendBtn');

// ── Tab switching ─────────────────────────────────────────────
document.querySelectorAll('.tab').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
    if (btn.dataset.tab === 'corpus') loadCorpus();
  });
});

// ── Add a message bubble ──────────────────────────────────────
function addMessage(text, role) {
  const msg     = document.createElement('div');
  msg.className = `msg ${role}`;
  msg.innerHTML = `
    <div class="avatar">${role === 'user' ? '👤' : '🤖'}</div>
    <div class="bubble">${text}</div>
  `;
  messagesDiv.appendChild(msg);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

// ── Send question to Flask backend ───────────────────────────
async function sendMessage(text) {
  const question = (text || userInput.value).trim();
  if (!question) return;

  userInput.value  = '';
  sendBtn.disabled = true;
  addMessage(question, 'user');

  // Show typing indicator
  const typing     = document.createElement('div');
  typing.className = 'msg bot';
  typing.id        = 'typing';
  typing.innerHTML = `<div class="avatar">🤖</div><div class="bubble">Searching corpus...</div>`;
  messagesDiv.appendChild(typing);
  messagesDiv.scrollTop = messagesDiv.scrollHeight;

  try {
    const res  = await fetch('/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question })
    });
    const data = await res.json();
    typing.remove();
    addMessage(data.answer, 'bot');
  } catch (e) {
    typing.remove();
    addMessage('⚠️ Could not reach the server. Is Flask running?', 'bot');
  }

  sendBtn.disabled = false;
  userInput.focus();
}

// ── Event listeners ───────────────────────────────────────────
sendBtn.addEventListener('click', () => sendMessage());
userInput.addEventListener('keydown', e => { if (e.key === 'Enter') sendMessage(); });
document.querySelectorAll('.chip').forEach(c =>
  c.addEventListener('click', () => sendMessage(c.textContent)));

// ── Load corpus tab content ───────────────────────────────────
async function loadCorpus() {
  const container = document.getElementById('corpus-list');
  if (container.dataset.loaded) return;

  const res    = await fetch('/api/corpus');
  const corpus = await res.json();
  container.innerHTML = '';

  corpus.forEach(doc => {
    const card     = document.createElement('div');
    card.className = 'corpus-card';
    card.innerHTML = `
      <div class="src">${doc.source}</div>
      <h3>${doc.topic}</h3>
      <div class="preview">${doc.content.slice(0, 300)}...</div>
    `;
    card.addEventListener('click', () => card.classList.toggle('open'));
    container.appendChild(card);
  });

  container.dataset.loaded = 'true';
}