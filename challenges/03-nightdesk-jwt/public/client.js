const $ = (id) => document.getElementById(id);
let activeToken = '';
let records = [];

function status(message, error = false) {
  $('status').textContent = message;
  $('status').classList.toggle('error', error);
}

async function getJSON(url, token) {
  const response = await fetch(url, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    cache: 'no-store',
  });
  const body = await response.json();
  return { response, body };
}

function make(tag, className, content) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (content !== undefined) node.textContent = content;
  return node;
}

function renderRecords() {
  const root = $('records');
  root.replaceChildren();
  for (const record of records) {
    const card = make('article', 'card');
    const top = make('div', 'recordtop');
    top.append(make('span', 'record-id', record.id));
    top.append(make('span', `chip${record.classification === 'restricted' ? ' locked' : ''}`, record.classification));
    card.append(top, make('h3', '', record.title), make('p', 'desc', record.description));
    const bottom = make('div', 'recordfoot');
    bottom.append(make('small', '', `UPDATED ${record.updated}`));
    const button = make('button', 'action', record.classification === 'restricted' ? 'Request access' : 'View record');
    button.addEventListener('click', () => openRecord(record.id));
    bottom.append(button);
    card.append(bottom);
    root.append(card);
  }
}

async function refreshIndex() {
  try {
    const { response, body } = await getJSON('/api/archive', activeToken);
    if (!response.ok) throw new Error(body.message || 'Authorization failed');
    records = body.entries;
    $('identity').textContent = `${body.session.id} / ${body.session.role.toUpperCase()}`;
    renderRecords();
    status(`Session accepted. Clearance: ${body.session.role}.`);
  } catch (error) {
    $('identity').textContent = 'UNKNOWN / TOKEN REJECTED';
    status(error.message, true);
  }
}

async function openRecord(id) {
  const viewer = $('viewer');
  viewer.classList.add('visible');
  viewer.textContent = `Opening ${id}…`;
  try {
    const { response, body } = await getJSON(`/api/archive?entry=${encodeURIComponent(id)}`, activeToken);
    if (!response.ok) {
      viewer.textContent = `${body.code || response.status}\n${body.message || 'Unable to open record.'}`;
      return;
    }
    viewer.textContent = `${body.entry.id} / ${body.entry.title}\n-----------------------------\n${body.entry.content}`;
  } catch (error) {
    viewer.textContent = `NETWORK ERROR: ${error.message}`;
  }
}

async function issueGuest() {
  try {
    const { response, body } = await getJSON('/api/session');
    if (!response.ok || !body.token) throw new Error('Could not issue guest token.');
    activeToken = body.token;
    $('token').value = activeToken;
    $('viewer').classList.remove('visible');
    await refreshIndex();
  } catch (error) {
    status(error.message, true);
  }
}

$('apply').addEventListener('click', async () => {
  activeToken = $('token').value.trim();
  $('viewer').classList.remove('visible');
  await refreshIndex();
});
$('reset').addEventListener('click', issueGuest);
$('copy').addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText($('token').value.trim());
    status('Token copied to clipboard.');
  } catch {
    status('Clipboard unavailable; select the token to copy it.', true);
  }
});
issueGuest();
