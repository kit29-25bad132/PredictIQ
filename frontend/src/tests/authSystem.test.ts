/**
 * Predict IQ - Phase 4 authentication verification suite.
 *
 * Runs under `npx tsx src/tests/authSystem.test.ts` (same harness style as
 * alarmSystem.test.ts). All Supabase network interaction and all fetch calls
 * are mocked: no live service, no credentials, no production data.
 *
 * Covers: session restoration, expiry, auth-state changes, single listener,
 * login/signup/logout, password reset (enumeration-safe), OAuth callback
 * exchange, API token attachment, no token on public/device paths,
 * the single 401 refresh-retry (no loops), 403/404 classification,
 * no-membership handling, route-guard decisions and config validation.
 */

import { AuthSessionManager, humanizeAuthError, resolveAuthCallback, SessionLike } from '../lib/authSession';
import {
  buildSignInPath,
  getAuthGuardDecision,
  isPublicAuthRoute,
  resolvePostSignInPath,
  shouldRenderPrivateContent,
  prepareGoogleRedirect,
  consumeOAuthReturnPath,
  safeReturnPath,
  isRootAuthCallback,
} from '../lib/authGuard';
import { readSupabaseConfig, SUPABASE_CONFIG_ERROR } from '../lib/supabaseClient';
import api, { ApiError, isOrganizationAccessError } from '../services/api';

let passedCount = 0;
let totalCount = 0;

function assert(condition: boolean, testName: string) {
  totalCount++;
  if (condition) {
    console.log(`  [PASS] Test ${totalCount}: ${testName}`);
    passedCount++;
  } else {
    console.error(`  [FAIL] Test ${totalCount}: ${testName}`);
    throw new Error(`Test assertion failed for: ${testName}`);
  }
}

const tick = () => new Promise((resolve) => setTimeout(resolve, 0));

{
  const localValues = new Map<string, string>();
  const productionValues = new Map<string, string>();
  const storage = (values: Map<string, string>) => ({
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => { values.set(key, value); },
    removeItem: (key: string) => { values.delete(key); },
  });
  const local = storage(localValues), production = storage(productionValues);
  assert(prepareGoogleRedirect('http://localhost:3000', '?next=%2Fmeypporul', local) === 'http://localhost:3000/auth/callback', 'Local OAuth stays on localhost with a fixed callback.');
  assert(prepareGoogleRedirect('https://predictiq-neon.vercel.app', '', production) === 'https://predictiq-neon.vercel.app/auth/callback', 'Production OAuth stays on its origin.');
  assert(consumeOAuthReturnPath(production) === '/dashboard', 'Production return state is independent of localhost.');
  assert(consumeOAuthReturnPath(local) === '/meypporul', 'Google preserves the protected research destination.');
  assert(consumeOAuthReturnPath(local) === '/dashboard', 'Return state is consumed once.');
  for (const unsafe of ['//evil.example', '/\\evil.example', 'https://evil.example', '/auth/callback', '/reset-password', '/signin', '/\nevil']) {
    assert(safeReturnPath(unsafe) === '/dashboard', 'Unsafe or authentication-loop destination rejected.');
  }
  assert(isRootAuthCallback('/', '?code=synthetic-test-code', ''), 'Legacy root code callbacks enter callback handling.');
  assert(isRootAuthCallback('/', '', '#error=access_denied'), 'Root provider-error callbacks enter callback handling.');
  assert(!isRootAuthCallback('/', '', ''), 'Ordinary landing page remains public.');
  assert(!isRootAuthCallback('/meypporul', '?code=unrelated', ''), 'Protected routes are not reclassified as root callbacks.');
  assert(!humanizeAuthError({message:'unexpected sensitive provider response'}).includes('sensitive'), 'Unknown provider errors are not reflected to the UI.');
}

// ============================================================================
// Fake Supabase auth (mocks all external network interaction)
// ============================================================================

interface FakeState {
  session: SessionLike | null;
  listeners: Array<(event: string, session: SessionLike | null) => void>;
  listenerCount: number;
  refreshCalls: number;
  signOutCalls: number;
  signOutError: { message: string } | null;
  passwordError: { message: string } | null;
  signUpSession: SessionLike | null;
  signUpError: { message: string } | null;
  oauthError: { message: string } | null;
  resetError: { message: string } | null;
  updateError: { message: string } | null;
  exchangeError: { message: string } | null;
  initializeError: { message: string; code?: string } | null;
  initializeCalls: number;
  exchangeCalls: number;
  refreshSession: SessionLike | null;
  oauthRedirectTo: string | null;
}

function createFakeSupabase(): { client: any; state: FakeState } {
  const state: FakeState = {
    session: null,
    listeners: [],
    listenerCount: 0,
    refreshCalls: 0,
    signOutCalls: 0,
    signOutError: null,
    passwordError: null,
    signUpSession: null,
    signUpError: null,
    oauthError: null,
    resetError: null,
    updateError: null,
    exchangeError: null,
    initializeError: null,
    initializeCalls: 0,
    exchangeCalls: 0,
    refreshSession: null,
    oauthRedirectTo: null,
  };

  const client = {
    auth: {
      initialize: async () => {
        state.initializeCalls += 1;
        return { error: state.initializeError };
      },
      getSession: async () => ({ data: { session: state.session } }),
      onAuthStateChange(cb: (event: string, session: SessionLike | null) => void) {
        state.listenerCount += 1;
        state.listeners.push(cb);
        return { data: { subscription: { unsubscribe() {} } } };
      },
      signInWithPassword: async (_input: { email: string; password: string }) => ({
        data: { session: state.session },
        error: state.passwordError,
      }),
      signUp: async (_input: { email: string; password: string }) => ({
        data: { session: state.signUpSession, user: { id: 'u-1' } },
        error: state.signUpError,
      }),
      signInWithOAuth: async (input: { provider: string; options?: { redirectTo?: string } }) => {
        state.oauthRedirectTo = input.options?.redirectTo ?? null;
        return { data: {}, error: state.oauthError };
      },
      signOut: async () => {
        state.signOutCalls += 1;
        return { error: state.signOutError };
      },
      resetPasswordForEmail: async () => ({ error: state.resetError }),
      updateUser: async () => ({ error: state.updateError }),
      refreshSession: async () => {
        state.refreshCalls += 1;
        state.session = state.refreshSession;
        return { data: { session: state.refreshSession } };
      },
      exchangeCodeForSession: async () => {
        state.exchangeCalls += 1;
        return { data: {}, error: state.exchangeError };
      },
    },
  };

  return { client, state };
}

function makeSession(token: string, expiresInSec = 3600, email = 'user@example.com'): SessionLike {
  return {
    access_token: token,
    expires_at: Math.floor(Date.now() / 1000) + expiresInSec,
    user: { id: 'user-1', email },
  };
}

console.log('================================================================');
console.log('PREDICT IQ - PHASE 4 AUTHENTICATION VERIFICATION SUITE');
console.log('================================================================\n');

// ============================================================================
// 1. Supabase configuration validation (no silent mock auth)
// ============================================================================
console.log('-- Configuration --');
{
  assert(readSupabaseConfig({}) === null, 'Missing VITE_SUPABASE_* values are detected (no mock fallback).');
  assert(
    readSupabaseConfig({ VITE_SUPABASE_URL: 'not-a-url', VITE_SUPABASE_ANON_KEY: 'k' }) === null,
    'Malformed Supabase URL is rejected.'
  );
  const config = readSupabaseConfig({
    VITE_SUPABASE_URL: 'https://proj.supabase.co/',
    VITE_SUPABASE_ANON_KEY: 'public-anon-key',
  });
  assert(
    config !== null && config.url === 'https://proj.supabase.co' && config.anonKey === 'public-anon-key',
    'Valid public config is read and normalised.'
  );
  assert(
    SUPABASE_CONFIG_ERROR.includes('VITE_SUPABASE_URL'),
    'Configuration error message names the required variables.'
  );
  assert(
    !SUPABASE_CONFIG_ERROR.toLowerCase().includes('service_role'),
    'Configuration error never mentions service-role material.'
  );
}

// ============================================================================
// 2. Session restoration, auth-state changes, listener discipline
// ============================================================================
console.log('\n-- Session restoration & state --');
{
  const { client, state } = createFakeSupabase();
  state.session = makeSession('token-initial');
  const manager = new AuthSessionManager(client);

  assert(manager.getStatus() === 'loading', 'Status starts as loading before restoration resolves (no dashboard flash).');
  manager.start();
  await tick();
  assert(manager.getStatus() === 'authenticated', 'Restored session authenticates the manager.');
  assert(manager.getAccessToken() === 'token-initial', 'Restored access token is exposed to the API client.');
  assert(manager.getUser()?.email === 'user@example.com', 'Authenticated user identity is available.');

  manager.start();
  manager.start();
  assert(state.listenerCount === 1, 'Starting twice registers exactly one auth listener (no duplicates).');

  let seen: string[] = [];
  const unsubscribe = manager.subscribe((status) => seen.push(status));
  assert(seen[0] === 'authenticated', 'New subscribers immediately receive the current state.');
  state.session = makeSession('token-rotated');
  state.listeners.forEach((cb) => cb('TOKEN_REFRESHED', state.session));
  assert(manager.getAccessToken() === 'token-rotated', 'Auth-state changes update the active token.');
  assert(seen[seen.length - 1] === 'authenticated', 'Listeners observe state changes.');
  unsubscribe();

  state.session = null;
  state.listeners.forEach((cb) => cb('SIGNED_OUT', null));
  assert(manager.getStatus() === 'unauthenticated' && manager.getAccessToken() === null, 'Sign-out event clears auth state.');
}

// ============================================================================
// 3. Expiry, refresh, invalidation
// ============================================================================
console.log('\n-- Expiry & refresh --');
{
  const { client, state } = createFakeSupabase();
  state.session = makeSession('expired-token', -60);
  const manager = new AuthSessionManager(client);
  manager.start();
  await tick();
  assert(manager.getAccessToken() === null, 'An expired session never yields an access token.');

  state.refreshSession = makeSession('fresh-token');
  const [refreshed, concurrentRefresh] = await Promise.all([
    manager.refreshAccessToken(),
    manager.refreshAccessToken(),
  ]);
  assert(refreshed === 'fresh-token' && concurrentRefresh === 'fresh-token', 'Concurrent callers share the refreshed access token.');
  assert(state.refreshCalls === 1, 'Concurrent 401 recoveries share one Supabase refresh request.');
  assert(manager.getAccessToken() === 'fresh-token', 'Refreshed token becomes the active token.');

  state.refreshSession = null;
  const failedRefresh = await manager.refreshAccessToken();
  assert(failedRefresh === null, 'Failed refresh returns null instead of throwing.');

  manager.invalidateSession();
  assert(
    manager.getStatus() === 'unauthenticated' && manager.getAccessToken() === null,
    'invalidateSession (final 401) drops local auth state without a network call.'
  );
}

// ============================================================================
// 4. Login / signup / logout / recovery flows
// ============================================================================
console.log('\n-- Authentication flows --');
{
  const { client, state } = createFakeSupabase();
  const manager = new AuthSessionManager(client);

  state.passwordError = { message: 'Invalid login credentials' };
  const badLogin = await manager.signInWithPassword('a@b.co', 'wrong');
  assert(badLogin.ok === false && badLogin.error === 'Incorrect email or password.', 'Invalid credentials are humanized, not raw.');

  state.passwordError = null;
  const goodLogin = await manager.signInWithPassword('a@b.co', 'correct-horse');
  assert(goodLogin.ok === true, 'Successful sign-in reports success.');

  state.signUpSession = null;
  state.signUpError = null;
  const verifySignup = await manager.signUp('new@user.co', 'long-enough-pw');
  assert(
    verifySignup.ok === true && verifySignup.needsEmailVerification === true,
    'Sign-up without a session requests email verification (no fake session).'
  );

  state.signUpSession = makeSession('immediate-token');
  const immediateSignup = await manager.signUp('instant@user.co', 'long-enough-pw');
  assert(
    immediateSignup.ok === true && !immediateSignup.needsEmailVerification,
    'Sign-up with auto-confirm proceeds straight to an authenticated session.'
  );

  state.signUpError = { message: 'Signups not allowed for this instance' };
  const disabledSignup = await manager.signUp('x@y.co', 'long-enough-pw');
  assert(disabledSignup.ok === false, 'Registration-disabled deployments surface a real error.');
  state.signUpError = null;

  const google = await manager.signInWithGoogle('https://app.example.com/auth/callback');
  assert(google.ok === true, 'Google OAuth start succeeds when Supabase accepts it.');
  assert(
    state.oauthRedirectTo === 'https://app.example.com/auth/callback',
    'Google OAuth uses the /auth/callback redirect URL.'
  );
  state.oauthError = { message: 'Provider is not enabled for this project' };
  const googleDown = await manager.signInWithGoogle('https://app.example.com/auth/callback');
  assert(
    googleDown.ok === false && googleDown.error?.includes('not enabled'),
    'Unconfigured Google provider is reported honestly (never pretended to work).'
  );
  state.oauthError = null;

  // Enumeration-safe password recovery.
  state.resetError = { message: 'User not found' };
  const unknownUser = await manager.requestPasswordReset('nobody@example.com');
  assert(unknownUser.ok === true, 'Password reset never reveals whether an account exists.');
  state.resetError = { message: 'SMTP server not reachable' };
  const smtpDown = await manager.requestPasswordReset('somebody@example.com');
  assert(smtpDown.ok === false, 'Infrastructure failures are still surfaced to the user.');
  state.resetError = null;
  const resetSent = await manager.requestPasswordReset('somebody@example.com');
  assert(resetSent.ok === true, 'Valid reset request reports success generically.');

  // Password update (recovery session).
  state.updateError = { message: 'Password should be at least 6 characters' };
  const weak = await manager.updatePassword('abc');
  assert(weak.ok === false, 'Weak new password is rejected with readable copy.');
  state.updateError = null;
  const strong = await manager.updatePassword('a-strong-enough-password');
  assert(strong.ok === true, 'Strong new password is accepted.');

  // Logout clears local state even when the network call fails.
  state.session = makeSession('to-be-cleared');
  manager.start();
  await tick();
  state.signOutError = { message: 'network down' };
  const failedSignOut = await manager.signOut();
  assert(failedSignOut.ok === false, 'Failed sign-out network call reports failure.');
  assert(
    manager.getStatus() === 'unauthenticated' && manager.getAccessToken() === null,
    'Local auth state clears even when sign-out fails (no stuck session).'
  );
  state.signOutError = null;
  state.signOutCalls = 0;
  state.session = makeSession('valid-again');
  state.listeners.forEach((cb) => cb('SIGNED_IN', state.session));
  const okSignOut = await manager.signOut();
  assert(okSignOut.ok === true && state.signOutCalls === 1, 'Successful sign-out calls Supabase once and clears state.');

  // OAuth/PKCE callback exchange.
  state.exchangeError = null;
  const exchanged = await manager.exchangeCode('auth-code-123');
  assert(exchanged.ok === true, 'Auth callback code exchange succeeds.');
  state.exchangeError = { message: 'bad code' };
  const badExchange = await manager.exchangeCode('bad-code');
  assert(badExchange.ok === false, 'Invalid callback code surfaces a real error.');
}

// ============================================================================
// 4b. OAuth/PKCE callback: the authorization code is exchanged exactly once
// ============================================================================
console.log('\n-- OAuth callback (single PKCE exchange) --');
{
  const { client, state } = createFakeSupabase();
  const manager = new AuthSessionManager(client);
  let exchanges = 0;
  const countExchange = async (_code: string) => {
    exchanges += 1;
    return { ok: true };
  };

  // 1. The shared client already exchanged during initialization: no second try.
  const delegated = await resolveAuthCallback({
    oauthError: null,
    readCode: () => null,
    initialize: () => manager.initializeAuth(),
    exchange: countExchange,
  });
  assert(
    delegated.kind === 'delegated' && exchanges === 0 && state.initializeCalls === 1,
    'Client-handled callback never starts a second exchange (verifier stays intact).'
  );

  // 2. Initialization reported the failure: surface it, never retry a spent code.
  state.initializeError = {
    message: 'PKCE code verifier not found in storage.',
    code: 'pkce_code_verifier_not_found',
  };
  const initFailed = await resolveAuthCallback({
    oauthError: null,
    readCode: () => 'leftover-code',
    initialize: () => manager.initializeAuth(),
    exchange: countExchange,
  });
  assert(initFailed.kind === 'failed' && exchanges === 0, 'A failed client exchange is not retried.');
  assert(
    initFailed.kind === 'failed' && initFailed.error === 'This sign-in attempt could not be verified. Please try signing in again.',
    'Verifier-missing failures are humanized on the callback screen.'
  );
  assert(
    humanizeAuthError({ message: 'PKCE code verifier not found in storage.', code: 'pkce_code_verifier_not_found' }) ===
      'This sign-in attempt could not be verified. Please try signing in again.',
    'PKCE verifier errors map to actionable copy.'
  );
  state.initializeError = null;

  // 3. The client left the code behind: exactly one manual exchange.
  const manual = await resolveAuthCallback({
    oauthError: null,
    readCode: () => 'auth-code-999',
    initialize: () => manager.initializeAuth(),
    exchange: (code) => manager.exchangeCode(code),
  });
  assert(
    manual.kind === 'exchanged' && state.exchangeCalls === 1 && exchanges === 0,
    'An unhandled authorization code is exchanged exactly once.'
  );

  // 4. An invalid/expired code fails loudly.
  state.exchangeError = { message: 'invalid_grant' };
  const manualFailed = await resolveAuthCallback({
    oauthError: null,
    readCode: () => 'spent-code',
    initialize: () => manager.initializeAuth(),
    exchange: (code) => manager.exchangeCode(code),
  });
  assert(
    manualFailed.kind === 'failed' && state.exchangeCalls === 2,
    'Expired or invalid authorization codes surface a real error.'
  );
  state.exchangeError = null;

  // 5. Provider error redirects short-circuit before any exchange.
  const initCallsBefore = state.initializeCalls;
  const providerError = await resolveAuthCallback({
    oauthError: 'Google denied the request',
    readCode: () => 'code',
    initialize: () => manager.initializeAuth(),
    exchange: countExchange,
  });
  assert(
    providerError.kind === 'failed' && providerError.error === 'Google denied the request',
    'OAuth provider errors are surfaced verbatim.'
  );
  assert(
    state.initializeCalls === initCallsBefore && exchanges === 0,
    'Provider error redirects never attempt an exchange.'
  );
}

// ============================================================================
// 5. Route guard decisions (no flash, preserved destination)
// ============================================================================
console.log('\n-- Route guard --');
{
  assert(getAuthGuardDecision('loading') === 'loading', 'Loading state blocks private rendering.');
  assert(!shouldRenderPrivateContent('loading'), 'Private content never renders while restoring (no flash).');
  assert(!shouldRenderPrivateContent('unauthenticated'), 'Signed-out visitors never see the dashboard.');
  assert(shouldRenderPrivateContent('authenticated'), 'Authenticated users render the dashboard.');
  assert(getAuthGuardDecision('unauthenticated') === 'redirect-signin', 'Signed-out visitors are sent to sign-in.');

  assert(buildSignInPath('/predictions') === `/signin?next=${encodeURIComponent('/predictions')}`, 'Intended destination is preserved.');
  assert(buildSignInPath('//evil.example') === '/signin', 'Protocol-relative destinations are rejected.');
  assert(buildSignInPath(null) === '/signin', 'Missing destination falls back to /signin.');
  assert(buildSignInPath('/signin') === '/signin', 'Sign-in does not chain into itself.');

  assert(resolvePostSignInPath('') === '/dashboard', 'Post-sign-in default destination is the dashboard.');
  assert(resolvePostSignInPath('?next=%2Falerts') === '/alerts', 'Preserved destination is honoured after sign-in.');
  assert(resolvePostSignInPath('?next=javascript:alert(1)') === '/dashboard', 'Unsafe destinations are discarded.');
  assert(resolvePostSignInPath('?next=/signin') === '/dashboard', 'Sign-in/signup targets are not looped.');

  assert(isPublicAuthRoute('/') && isPublicAuthRoute('/signin') && isPublicAuthRoute('/reset-password'), 'Auth routes and landing page are public.');
  assert(!isPublicAuthRoute('/predictions'), 'Dashboard routes are private.');
}

// ============================================================================
// 6. API token integration (mocked fetch, no network)
// ============================================================================

interface RecordedRequest {
  url: string;
  method?: string;
  headers: Record<string, string>;
  credentials?: RequestInit['credentials'];
  body?: BodyInit | null;
}

function withMockedFetch(
  responder: (request: RecordedRequest, callIndex: number) => { status: number; body: any },
  run: (recorded: RecordedRequest[]) => Promise<void>
) {
  const recorded: RecordedRequest[] = [];
  const originalFetch = (globalThis as any).fetch;
  (globalThis as any).fetch = async (url: string, options: RequestInit = {}) => {
    const headers = { ...((options.headers as Record<string, string>) || {}) };
    const entry: RecordedRequest = {
      url: String(url),
      method: options.method,
      headers,
      credentials: options.credentials,
      body: options.body,
    };
    recorded.push(entry);
    const result = responder(entry, recorded.length - 1);
    return {
      ok: result.status >= 200 && result.status < 300,
      status: result.status,
      statusText: 'Mocked',
      json: async () => result.body,
    };
  };
  return run(recorded).finally(() => {
    (globalThis as any).fetch = originalFetch;
  });
}

console.log('\n-- API token attachment --');
{
  const TOKEN = 'user-access-token';
  api.setAuthTokenProvider(() => TOKEN);
  api.setRefreshTokenHandler(async () => null);
  api.setUnauthorizedHandler(() => {});

  await withMockedFetch(
    () => ({ status: 200, body: [] }),
    async (recorded) => {
      await api.getMachines();
      await api.getHealth();
      await api.getAlerts();

      const machines = recorded.find((r) => r.url.endsWith('/api/machines'))!;
      const health = recorded.find((r) => r.url.endsWith('/api/health'))!;

      assert(
        machines.headers['Authorization'] === `Bearer ${TOKEN}`,
        'Authenticated user API calls carry the Supabase access token.'
      );
      assert(!('Authorization' in health.headers), 'Public health endpoint receives no user token.');
      assert(
        recorded.every((r) => !('X-API-Key' in r.headers)),
        'No device API key is ever sent from browser code.'
      );
    }
  );

  await withMockedFetch(
    () => ({ status: 200, body: { success: true } }),
    async (recorded) => {
      await api.acknowledgeAlert(7);
      const alert = recorded.find((r) => r.url.includes('/api/alerts/7/acknowledge'))!;
      assert(alert.headers['Authorization'] === `Bearer ${TOKEN}`, 'User mutations carry the Supabase access token.');
      assert(alert.credentials === undefined, 'User mutations do not rely on a separate cookie credential.');
    }
  );

  api.setAuthTokenProvider(null);
  api.setRefreshTokenHandler(null);
  api.setUnauthorizedHandler(null);
}

console.log('\n-- 401 refresh-and-retry discipline --');
{
  // Success path: one refresh, one retry, request succeeds.
  let refreshCount = 0;
  let unauthorizedCount = 0;
  api.setAuthTokenProvider(() => 'stale-token');
  api.setRefreshTokenHandler(async () => {
    refreshCount += 1;
    return 'fresh-token';
  });
  api.setUnauthorizedHandler(() => {
    unauthorizedCount += 1;
  });

  await withMockedFetch(
    (_req, callIndex) => (callIndex === 0 ? { status: 401, body: { detail: 'Token expired' } } : { status: 200, body: [] }),
    async (recorded) => {
      const result = await api.getMachines();
      assert(Array.isArray(result), 'Request succeeds after the single refresh-and-retry.');
      assert(refreshCount === 1, 'Exactly one refresh is attempted on 401.');
      assert(recorded.length === 2, 'Exactly two requests: original + one retry.');
      assert(
        recorded[1].headers['Authorization'] === 'Bearer fresh-token',
        'Retry carries the refreshed access token.'
      );
      assert(unauthorizedCount === 0, 'No sign-out when the retry succeeds.');
    }
  );

  // Dead session: retry still 401 -> stop, notify once, never loop.
  refreshCount = 0;
  unauthorizedCount = 0;
  api.setRefreshTokenHandler(async () => {
    refreshCount += 1;
    return 'still-bad-token';
  });

  await withMockedFetch(
    () => ({ status: 401, body: { detail: 'Invalid token' } }),
    async (recorded) => {
      let error: unknown = null;
      try {
        await api.getMachines();
      } catch (err) {
        error = err;
      }
      assert(error instanceof ApiError && error.status === 401, 'Persistent 401 surfaces as ApiError(401).');
      assert(refreshCount === 1, 'Refresh is attempted at most once (no infinite refresh loop).');
      assert(recorded.length === 2, 'At most one retry is issued for a dead session.');
      assert(unauthorizedCount === 1, 'The unauthorized handler fires exactly once.');
    }
  );

  // Refresh yields nothing -> no retry at all.
  refreshCount = 0;
  api.setRefreshTokenHandler(async () => {
    refreshCount += 1;
    return null;
  });

  await withMockedFetch(
    () => ({ status: 401, body: { detail: 'no refresh available' } }),
    async (recorded) => {
      let error: unknown = null;
      try {
        await api.getMachines();
      } catch (err) {
        error = err;
      }
      assert(error instanceof ApiError && error.status === 401, 'Unrefreshable session fails with 401.');
      assert(recorded.length === 1, 'No retry is issued when refresh yields no token.');
    }
  );

  api.setAuthTokenProvider(null);
  api.setRefreshTokenHandler(null);
  api.setUnauthorizedHandler(null);
}

// Model evaluation uses the same Supabase access-token and bounded recovery
// path as every other protected human endpoint.
{
  let refreshCount = 0;
  let unauthorizedCount = 0;
  api.setAuthTokenProvider(() => 'expired-user-token');
  api.setRefreshTokenHandler(async () => {
    refreshCount += 1;
    return 'refreshed-user-token';
  });
  api.setUnauthorizedHandler(() => { unauthorizedCount += 1; });
  await withMockedFetch(
    (request) => request.headers.Authorization === 'Bearer expired-user-token'
      ? { status: 401, body: { detail: 'Expired token.' } }
      : {
        status: 200,
        body: {
          evaluated: true,
          ground_truth_count: 1,
          evaluated_count: 1,
          correct_count: 1,
          incorrect_count: 0,
          labeled_count: 1,
          positive_count: 1,
          negative_count: 0,
          excluded_ambiguous_label: 0,
          excluded_non_finite: 0,
          excluded_unknown_outcome: 0,
        },
      },
    async (recorded) => {
      const evaluation = await api.getModelEvaluation();
      assert(evaluation.evaluated && evaluation.ground_truth_count === 1, 'Organization evaluation returns real response data.');
      assert(recorded.length === 2, 'An expired token causes exactly one bounded refresh retry.');
      assert(recorded[0].headers.Authorization === 'Bearer expired-user-token', 'The original Supabase access token is attached.');
      assert(recorded[1].headers.Authorization === 'Bearer refreshed-user-token', 'The refreshed Supabase token is attached to the retry.');
      assert(recorded.every((request) => request.credentials !== 'include'), 'Evaluation does not use a separate cookie credential.');
      assert(refreshCount === 1, 'Evaluation refreshes at most once.');
      assert(unauthorizedCount === 0, 'A successful token recovery keeps the user session valid.');
    },
  );

  refreshCount = 0;
  unauthorizedCount = 0;
  api.setAuthTokenProvider(() => 'expired-user-token');
  api.setRefreshTokenHandler(async () => {
    refreshCount += 1;
    return 'still-invalid-user-token';
  });
  api.setUnauthorizedHandler(() => { unauthorizedCount += 1; });
  await withMockedFetch(
    () => ({ status: 401, body: { detail: 'Session expired.' } }),
    async (recorded) => {
      let error: unknown = null;
      try {
        await api.getModelEvaluation();
      } catch (caught) {
        error = caught;
      }
      assert(error instanceof ApiError && error.status === 401, 'Persistent evaluation 401 is surfaced.');
      assert(recorded.length === 2, 'Persistent evaluation 401 stops after one recovery attempt.');
      assert(refreshCount === 1, 'Persistent evaluation 401 does not repeat token refresh.');
      assert(unauthorizedCount === 1, 'Failed recovery invalidates the user session once.');
    },
  );
  api.setAuthTokenProvider(null);
  api.setRefreshTokenHandler(null);
  api.setUnauthorizedHandler(null);
}

console.log('\n-- 403 / 404 and no-membership classification --');
{
  api.setAuthTokenProvider(() => 'user-token');

  await withMockedFetch(
    () => ({ status: 403, body: { detail: 'Insufficient organization role for this operation.' } }),
    async () => {
      let error: any = null;
      try {
        await api.getMachines();
      } catch (err) {
        error = err;
      }
      assert(error instanceof ApiError && error.status === 403, '403 is preserved with its status (not an auth failure).');
      assert(!isOrganizationAccessError(error), 'A plain role denial is not mistaken for missing membership.');
    }
  );

  await withMockedFetch(
    () => ({ status: 404, body: { detail: "Machine 'M-B' does not exist in registry." } }),
    async () => {
      let error: any = null;
      try {
        await api.getMachineDetails('M-B');
      } catch (err) {
        error = err;
      }
      assert(error instanceof ApiError && error.status === 404, 'Cross-tenant 404 keeps its status and message.');
      assert(!isOrganizationAccessError(error), 'Ordinary 404 is not treated as a membership problem.');
    }
  );

  await withMockedFetch(
    () => ({ status: 403, body: { detail: 'No active organization membership for this user.' } }),
    async () => {
      let error: any = null;
      try {
        await api.getMachines();
      } catch (err) {
        error = err;
      }
      assert(isOrganizationAccessError(error), 'Missing membership is recognised for the pending screen.');
      try {
        await api.getFleetStats();
        assert(false, 'getFleetStats must rethrow membership denials instead of masking them as zeros.');
      } catch (err) {
        assert(isOrganizationAccessError(err), 'getFleetStats rethrows the membership denial (no silent zero data).');
      }
    }
  );

  await withMockedFetch(
    () => ({ status: 404, body: { detail: 'Organization not found or access denied.' } }),
    async () => {
      let error: any = null;
      try {
        await api.getMachines();
      } catch (err) {
        error = err;
      }
      assert(isOrganizationAccessError(error), 'Non-disclosing organization denial maps to the pending screen.');
    }
  );

  assert(
    isOrganizationAccessError(new Error('boom')) === false,
    'Non-HTTP errors are never classified as organization denials.'
  );
  assert(
    !humanizeAuthError({ message: 'Invalid login credentials' }).includes('stack'),
    'Auth error humanization returns clean user-facing copy.'
  );

  api.setAuthTokenProvider(null);
}

// ============================================================================
// Summary
// ============================================================================
console.log('\n================================================================');
console.log(`ALL ${passedCount}/${totalCount} AUTH TESTS PASSED SUCCESSFULLY!`);
console.log('================================================================');
