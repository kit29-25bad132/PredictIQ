/** Real Supabase SDK, isolated storage and fake HTTP: never contacts a provider. */
import assert from 'node:assert/strict';
import { createClient } from '@supabase/supabase-js';

const values = new Map<string, string>();
const storage = {
  getItem: (key: string) => values.get(key) ?? null,
  setItem: (key: string, value: string) => { values.set(key, value); },
  removeItem: (key: string) => { values.delete(key); },
};
const session = {
  access_token: 'synthetic-test-access', refresh_token: 'synthetic-test-refresh',
  token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(Date.now()/1000)+3600,
  user: {id: 'test-user', aud: 'authenticated', role: 'authenticated', email: 'test@example.invalid', app_metadata: {}, user_metadata: {}, created_at: '2026-01-01T00:00:00Z'},
};
values.set('test-auth-storage', JSON.stringify(session));
let refreshCalls = 0, logoutCalls = 0;
const create = () => createClient('https://test.invalid', 'test-public-key', {
  auth: {storage, storageKey: 'test-auth-storage', persistSession: true, autoRefreshToken: false, detectSessionInUrl: false, flowType: 'pkce'},
  global: {fetch: async (input) => {
    const url = String(input);
    if (url.includes('/token?grant_type=refresh_token')) {
      refreshCalls++;
      return new Response(JSON.stringify({...session, access_token:'synthetic-refreshed-access'}), {status:200, headers:{'content-type':'application/json'}});
    }
    if (url.includes('/logout')) { logoutCalls++; return new Response(null, {status:204}); }
    throw new Error('Unexpected test HTTP request');
  }},
});
const first = create();
assert.equal((await first.auth.getSession()).data.session?.user.id, 'test-user');
assert.equal((await first.auth.refreshSession()).data.session?.access_token, 'synthetic-refreshed-access');
assert.equal(refreshCalls, 1);
const reloaded = create();
assert.equal((await reloaded.auth.getSession()).data.session?.access_token, 'synthetic-refreshed-access');
assert.equal((await reloaded.auth.signOut()).error, null);
assert.equal(logoutCalls, 1);
assert.equal(values.has('test-auth-storage'), false);
const afterLogout = create();
assert.equal((await afterLogout.auth.getSession()).data.session, null);
console.log('PASS: actual SDK storage restoration, refresh persistence, reload, logout removal and signed-out reload (8 assertions; mocked HTTP).');
