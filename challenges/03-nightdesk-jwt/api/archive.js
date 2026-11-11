import { decodeSession } from '../lib/auth.js';

const FLAG = process.env.SECFIKA_FLAG || 'SecFika{n0t_4ll_jwt_t0kens_n33d_a_s1gnature_77c4d9}';
const ENTRIES = [
  {
    id: 'ND-014', title: 'Infrastructure Night Log',
    classification: 'public', updated: '00:42 UTC',
    description: 'Routine checks from the midnight operations shift.',
    content: 'Cooling and backup power status: nominal. No incidents filed.'
  },
  {
    id: 'ND-026', title: 'Shift Handover Notes',
    classification: 'public', updated: '01:17 UTC',
    description: 'Handover notes from the previous desk operator.',
    content: 'All remaining tasks assigned. Visitor sessions are issued for read-only access.'
  },
  {
    id: 'ND-900', title: 'Director Sealed Briefing',
    classification: 'restricted', updated: '03:08 UTC',
    description: 'Restricted to administrators. Clearance is required to open this record.',
    content: FLAG
  }
];

function json(body, status = 200) {
  return Response.json(body, {
    status,
    headers: {
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff',
    },
  });
}

export function GET(request) {
  const header = request.headers.get('authorization') || '';
  const match = /^Bearer\s+([^\s]+)$/i.exec(header);
  if (!match) return json({ ok: false, code: 'TOKEN_REQUIRED', message: 'Bearer token required.' }, 401);

  let session;
  try {
    session = decodeSession(match[1]);
  } catch {
    return json({ ok: false, code: 'INVALID_SESSION', message: 'Session could not be verified.' }, 401);
  }

  const id = new URL(request.url).searchParams.get('entry');
  if (!id) {
    return json({
      ok: true,
      session: { id: session.sub, role: session.role },
      entries: ENTRIES.map(({ content, ...metadata }) => metadata),
    });
  }

  const entry = ENTRIES.find((row) => row.id === id);
  if (!entry) return json({ ok: false, code: 'NOT_FOUND', message: 'Record not found.' }, 404);
  if (entry.classification === 'restricted' && session.role !== 'admin') {
    return json({
      ok: false,
      code: 'CLEARANCE_REQUIRED',
      message: 'Administrator clearance required.',
      required: 'admin',
      current: session.role,
    }, 403);
  }
  return json({ ok: true, entry });
}
