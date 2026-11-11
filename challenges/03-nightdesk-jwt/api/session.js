import { issueGuestToken } from '../lib/auth.js';

export function GET() {
  return Response.json({
    ok: true,
    operator: { id: 'visitor-07', role: 'guest' },
    token: issueGuestToken(),
    expires_in: 3600,
  }, { headers: { 'Cache-Control': 'no-store' } });
}
