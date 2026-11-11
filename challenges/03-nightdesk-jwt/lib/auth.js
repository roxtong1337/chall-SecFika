import { createHmac, timingSafeEqual } from 'node:crypto';

const SIGNING_KEY = process.env.NIGHTDESK_SIGNING_KEY || 'local-ctf-key-replace-for-production';
const ISSUER = 'nightdesk';

function encode(value) {
  return Buffer.from(JSON.stringify(value)).toString('base64url');
}

function sign(unsigned) {
  return createHmac('sha256', SIGNING_KEY).update(unsigned).digest('base64url');
}

export function issueGuestToken() {
  const header = { typ: 'JWT', alg: 'HS256' };
  const payload = {
    iss: ISSUER,
    sub: 'visitor-07',
    role: 'guest',
    iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + 60 * 60,
  };
  const unsigned = `${encode(header)}.${encode(payload)}`;
  return `${unsigned}.${sign(unsigned)}`;
}

export function decodeSession(token) {
  if (typeof token !== 'string' || token.length > 4096) throw new Error('INVALID_TOKEN');
  const parts = token.split('.');
  if (parts.length !== 3 || !parts[0] || !parts[1]) throw new Error('INVALID_TOKEN');

  let header;
  let payload;
  try {
    header = JSON.parse(Buffer.from(parts[0], 'base64url').toString('utf8'));
    payload = JSON.parse(Buffer.from(parts[1], 'base64url').toString('utf8'));
  } catch {
    throw new Error('INVALID_TOKEN');
  }

  if (!header || header.typ !== 'JWT') throw new Error('INVALID_TOKEN');
  if (header.alg === 'HS256') {
    const correct = Buffer.from(sign(`${parts[0]}.${parts[1]}`), 'base64url');
    const provided = Buffer.from(parts[2], 'base64url');
    if (correct.length !== provided.length || !timingSafeEqual(correct, provided)) {
      throw new Error('INVALID_SIGNATURE');
    }
  } else if (header.alg === 'none' && parts[2] === '') {
    // INTENTIONAL CTF VULNERABILITY: unsigned JWTs are trusted.
  } else {
    throw new Error('INVALID_ALGORITHM');
  }

  if (!payload || payload.iss !== ISSUER || payload.sub !== 'visitor-07') throw new Error('INVALID_CLAIMS');
  if (!Number.isInteger(payload.exp) || payload.exp <= Date.now() / 1000) throw new Error('EXPIRED_TOKEN');
  if (typeof payload.role !== 'string') throw new Error('INVALID_CLAIMS');
  return payload;
}
