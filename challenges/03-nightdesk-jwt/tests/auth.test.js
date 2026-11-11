import test from 'node:test';
import assert from 'node:assert/strict';
import { GET as sessionGET } from '../api/session.js';
import { GET as archiveGET } from '../api/archive.js';

function call(token, entry) {
  return archiveGET(new Request(`https://ctf.example/api/archive${entry ? '?entry=' + entry : ''}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  }));
}
function encode(obj) {
  return Buffer.from(JSON.stringify(obj)).toString('base64url');
}

test('missing token is rejected', async () => {
  const response = call(null, 'ND-900');
  assert.equal(response.status, 401);
});

test('guest token reveals public entries but not secret', async () => {
  const session = await (await sessionGET()).json();
  const index = await call(session.token);
  assert.equal(index.status, 200);
  const entries = (await index.json()).entries;
  assert.equal(entries.length, 3);
  assert.ok(entries.every((entry) => !('content' in entry)));
  const restricted = await call(session.token, 'ND-900');
  assert.equal(restricted.status, 403);
});

test('tampering a signed token fails verification', async () => {
  const session = await (await sessionGET()).json();
  const [header, body, sig] = session.token.split('.');
  const payload = JSON.parse(Buffer.from(body, 'base64url'));
  payload.role = 'admin';
  const response = call(`${header}.${encode(payload)}.${sig}`, 'ND-900');
  assert.equal(response.status, 401);
});

test('deliberate alg none bug permits an admin forged token', async () => {
  const session = await (await sessionGET()).json();
  const [header, body] = session.token.split('.');
  const modifiedHeader = JSON.parse(Buffer.from(header, 'base64url'));
  const modifiedPayload = JSON.parse(Buffer.from(body, 'base64url'));
  modifiedHeader.alg = 'none';
  modifiedPayload.role = 'admin';
  const forged = `${encode(modifiedHeader)}.${encode(modifiedPayload)}.`;
  const response = call(forged, 'ND-900');
  assert.equal(response.status, 200);
  const data = await response.json();
  assert.match(data.entry.content, /^SecFika\{[^}]+\}$/);
});
