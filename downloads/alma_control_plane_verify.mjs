#!/usr/bin/env node
/**
 * alma_control_plane_verify.mjs
 *
 * Standalone, zero-dependency Node.js 22+ verification suite proving two
 * high-signal invariants from yetone/alma and yetone/alma-relay (MIT):
 *
 *   1. ThreadStateLedger snapshot-clobber guard + VanishGuard + non-overloaded
 *      `reason: "reset"` broadcast gating (postmortem/011 & postmortem/012).
 *   2. Isomorphic WebCrypto (`crypto.subtle`) P-256 ECDH + HKDF-SHA256 +
 *      AES-256-GCM handshake (`alma-relay-e2e/v1`), sliding 1024-slot replay
 *      window, and fail-closed active MITM / wrong-code rejection.
 *
 * Usage:
 *   node alma_control_plane_verify.mjs --self-test
 *   node alma_control_plane_verify.mjs --demo
 *   node alma_control_plane_verify.mjs --benchmark --trials 25
 */

import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { performance } from 'node:perf_hooks';

const subtle = globalThis.crypto.subtle;
const enc = new TextEncoder();
const dec = new TextDecoder();

// ============================================================================
// PART 1: ThreadStateLedger (PM-011 Snapshot-Clobber Guard & PM-012 Reset Gate)
// ============================================================================

export class ThreadStateLedger {
	constructor({ vanishWindowMs = 10 * 60 * 1000, maxEntries = 1000 } = {}) {
		this.vanishWindowMs = vanishWindowMs;
		this.maxEntries = maxEntries;
		this.liveWrites = new Map();
		this.tombstones = new Map();
		this.pathDropped = new Map();
		this.pendingReplacements = new Map();
		this.vanishAlerts = [];
	}

	#bound(map) {
		if (map.size <= this.maxEntries) return;
		const excess = map.size - this.maxEntries;
		let i = 0;
		for (const k of map.keys()) {
			map.delete(k);
			if (++i >= excess) break;
		}
	}

	markLiveWrite(messageId, now = Date.now()) {
		this.liveWrites.set(messageId, now);
		this.pathDropped.delete(messageId);
		this.#bound(this.liveWrites);
	}

	addTombstone(messageId, now = Date.now()) {
		this.tombstones.set(messageId, now);
		this.#bound(this.tombstones);
	}

	markPendingReplacement(messageId, now = Date.now()) {
		this.pendingReplacements.set(messageId, now);
		this.#bound(this.pendingReplacements);
	}

	clearPendingReplacement(messageId) {
		this.pendingReplacements.delete(messageId);
	}

	/**
	 * Three-way precedence from shared/lib/threadStateLedger.ts:
	 *   1. Genuine entry fetch (requestedAfter entryFence & not already applied) -> 'reconcile'
	 *   2. Empty live state without active new-chat handshake -> 'block'
	 *   3. Otherwise (live state exists or handshake owns slot) -> 'cache-metadata'
	 */
	decideSnapshotApplication({
		snapshotThreadId,
		expectedThreadId,
		fetchRequestedAt,
		entryFence,
		lastAppliedFetchStamp,
		hasLiveState,
		isNewChatHandshake,
	}) {
		const isFresh =
			snapshotThreadId === expectedThreadId &&
			typeof fetchRequestedAt === 'number' &&
			fetchRequestedAt > entryFence;
		const isGenuineFetch = isFresh && fetchRequestedAt !== lastAppliedFetchStamp;
		if (isGenuineFetch) return 'reconcile';
		if (!hasLiveState && !isNewChatHandshake) return 'block';
		return 'cache-metadata';
	}

	/**
	 * Cache patches (pre-warm / isGenerating flip / switch-away writeback) may
	 * update thread metadata ONLY — never replace the live message array.
	 */
	applyCacheMetadata(prev, cached) {
		if (!prev || prev.id !== cached.id) {
			return {
				...cached,
				messages: (cached.messages || []).filter((m) => !this.tombstones.has(m.id)),
			};
		}
		return { ...cached, messages: [...prev.messages] };
	}

	/**
	 * A snapshot may drop a live message ONLY if:
	 *   - the message id is tombstoned, OR
	 *   - the snapshot fetch was initiated AFTER the message's last live write.
	 */
	reconcileSnapshot(prev, snapshot, requestedAt, now = Date.now()) {
		const dropped = [];
		if (!prev || prev.id !== snapshot.id) {
			return {
				thread: {
					...snapshot,
					messages: snapshot.messages.filter((m) => !this.tombstones.has(m.id)),
				},
				dropped,
			};
		}

		const prevById = new Map(prev.messages.map((m) => [m.id, m]));
		const baseMessages = [];
		for (const snapMsg of snapshot.messages) {
			if (this.tombstones.has(snapMsg.id)) continue;
			const liveCopy = prevById.get(snapMsg.id);
			if (!liveCopy) {
				baseMessages.push(snapMsg);
				continue;
			}
			const liveTime = this.liveWrites.get(snapMsg.id) ?? 0;
			let chosen = liveTime > requestedAt ? liveCopy : snapMsg;
			const liveSlotId = liveCopy.metadata?.slotId;
			if (liveSlotId && chosen.metadata?.slotId !== liveSlotId) {
				chosen = { ...chosen, metadata: { ...chosen.metadata, slotId: liveSlotId } };
			}
			baseMessages.push(chosen);
		}

		const mergedMessages = [...baseMessages];
		const baseIds = new Set(baseMessages.map((m) => m.id));
		const mergedSlots = new Set(baseMessages.map((m) => m.metadata?.slotId).filter(Boolean));
		const mergedClaims = new Set(baseMessages.map((m) => m.metadata?.optimisticId).filter(Boolean));

		for (let i = 0; i < prev.messages.length; i++) {
			const liveMsg = prev.messages[i];
			if (baseIds.has(liveMsg.id) || this.tombstones.has(liveMsg.id)) continue;

			if (liveMsg.id.startsWith('optimistic-')) {
				if (mergedClaims.has(liveMsg.id)) continue;
				if (liveMsg.metadata?.slotId && mergedSlots.has(liveMsg.metadata.slotId)) continue;
				this.#insertBeforeFollowing(mergedMessages, liveMsg, prev.messages, i);
				continue;
			}

			const liveTime = this.liveWrites.get(liveMsg.id) ?? 0;
			if (liveTime > requestedAt) {
				// Snapshot predates live WS write -> preserve positionally.
				this.#insertBeforeFollowing(mergedMessages, liveMsg, prev.messages, i);
			} else {
				// Authoritative server exclusion (e.g. branch switch / server delete).
				dropped.push(liveMsg.id);
				this.pathDropped.set(liveMsg.id, now);
				this.#bound(this.pathDropped);
			}
		}

		return { thread: { ...snapshot, messages: mergedMessages }, dropped };
	}

	#insertBeforeFollowing(targetList, msg, prevMessages, prevIndex) {
		for (const after of prevMessages.slice(prevIndex + 1)) {
			const idx = targetList.findIndex(
				(m) => m.id === after.id || (after.id.startsWith('optimistic-') && m.metadata?.optimisticId === after.id),
			);
			if (idx >= 0) {
				targetList.splice(idx, 0, msg);
				return;
			}
		}
		targetList.push(msg);
	}

	/**
	 * VanishGuard (PM-011): detect and restore recently live-written messages
	 * that disappeared without tombstone, slot replacement, pathDrop, or retry claim.
	 */
	guardTransition(prev, next, now = Date.now()) {
		if (!prev || prev.id !== next.id) return { thread: next, restored: [] };
		const nextIds = new Set(next.messages.map((m) => m.id));
		const nextSlots = new Set(next.messages.map((m) => m.metadata?.slotId).filter(Boolean));
		const lost = prev.messages.filter((m) => {
			if (nextIds.has(m.id)) return false;
			if (m.id.startsWith('optimistic-')) return false;
			if (m.metadata?.slotId && nextSlots.has(m.metadata.slotId)) return false;
			if (this.tombstones.has(m.id)) return false;
			if (this.pathDropped.has(m.id)) return false;
			if (this.pendingReplacements.has(m.id)) return false;
			const liveTime = this.liveWrites.get(m.id);
			return liveTime !== undefined && now - liveTime < this.vanishWindowMs;
		});
		if (lost.length === 0) return { thread: next, restored: [] };

		const restoredMessages = [...next.messages];
		for (const m of lost) {
			const prevIdx = prev.messages.findIndex((p) => p.id === m.id);
			this.#insertBeforeFollowing(restoredMessages, m, prev.messages, prevIdx);
		}
		const restoredIds = lost.map((m) => m.id);
		this.vanishAlerts.push({ threadId: prev.id, restoredIds, at: now });
		return { thread: { ...next, messages: restoredMessages }, restored: restoredIds };
	}
}

/**
 * PM-012 non-overloaded broadcast gate:
 * `reason === 'reset'` updates `isGenerating` flag ONLY without firing
 * turn-completion side effects (clearing retryingMessageId / pins / placeholders).
 */
export function handleThreadGeneratingEvent(state, event) {
	const isTurnTransition = event.reason !== 'reset';
	return {
		...state,
		isGenerating: Boolean(event.isGenerating),
		retryingMessageId: isTurnTransition && !event.isGenerating ? null : state.retryingMessageId,
		completionSideEffectsRan: isTurnTransition && !event.isGenerating ? state.completionSideEffectsRan + 1 : state.completionSideEffectsRan,
	};
}

// ============================================================================
// PART 2: alma-relay-e2e/v1 (P-256 ECDH + HKDF-SHA256 + AES-256-GCM + Replay)
// ============================================================================

export const E2E_PROTOCOL = 'alma-relay-e2e/v1';
export const REPLAY_WINDOW = 1024;

function concat(...parts) {
	const total = parts.reduce((n, p) => n + p.length, 0);
	const out = new Uint8Array(total);
	let offset = 0;
	for (const p of parts) {
		out.set(p, offset);
		offset += p.length;
	}
	return out;
}

export function timingSafeEqual(a, b) {
	if (a.length !== b.length) return false;
	let diff = 0;
	for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
	return diff === 0;
}

export async function deriveRoutingToken(code) {
	const key = await subtle.importKey('raw', enc.encode(code), 'HKDF', false, ['deriveBits']);
	const bits = await subtle.deriveBits(
		{ name: 'HKDF', hash: 'SHA-256', salt: enc.encode(`${E2E_PROTOCOL}/routing`), info: new Uint8Array(0) },
		key,
		128,
	);
	return Buffer.from(bits).toString('base64url');
}

export async function generateEphemeralKeyPair() {
	const pair = await subtle.generateKey({ name: 'ECDH', namedCurve: 'P-256' }, false, ['deriveBits']);
	const publicKeyRaw = new Uint8Array(await subtle.exportKey('raw', pair.publicKey));
	return { privateKey: pair.privateKey, publicKeyRaw };
}

export async function deriveSessionKeys({
	privateKey,
	peerPublicKeyRaw,
	code,
	initiatorPublicKeyRaw,
	responderPublicKeyRaw,
	initiatorNonce,
	responderNonce,
}) {
	const peerPublicKey = await subtle.importKey('raw', peerPublicKeyRaw, { name: 'ECDH', namedCurve: 'P-256' }, false, []);
	const sharedBits = await subtle.deriveBits({ name: 'ECDH', public: peerPublicKey }, privateKey, 256);
	const dhKey = await subtle.importKey('raw', sharedBits, 'HKDF', false, ['deriveBits']);
	const transcript = new Uint8Array(
		await subtle.digest(
			'SHA-256',
			concat(enc.encode(E2E_PROTOCOL), initiatorPublicKeyRaw, responderPublicKeyRaw, initiatorNonce, responderNonce),
		),
	);
	const salt = enc.encode(code);
	const hkdf = (label) =>
		subtle
			.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt, info: concat(enc.encode(label), transcript) }, dhKey, 256)
			.then((b) => new Uint8Array(b));

	const [c2sBits, s2cBits, confirmResponder, confirmInitiator] = await Promise.all([
		hkdf('c2s|'),
		hkdf('s2c|'),
		hkdf('confirm-r|'),
		hkdf('confirm-i|'),
	]);
	const c2s = await subtle.importKey('raw', c2sBits, 'AES-GCM', false, ['encrypt', 'decrypt']);
	const s2c = await subtle.importKey('raw', s2cBits, 'AES-GCM', false, ['encrypt', 'decrypt']);
	return { c2s, s2c, confirmResponder, confirmInitiator };
}

export class ReplayWindow {
	constructor() {
		this.next = 0n;
		this.seen = new Uint32Array(REPLAY_WINDOW / 32);
	}
	fresh(c) {
		if (c >= this.next) return true;
		if (this.next - c > BigInt(REPLAY_WINDOW)) return false;
		const i = Number(c % BigInt(REPLAY_WINDOW));
		return (this.seen[i >>> 5] & (1 << (i & 31))) === 0;
	}
	accept(c) {
		if (c >= this.next) {
			const skipped = c - this.next;
			if (skipped >= BigInt(REPLAY_WINDOW)) {
				this.seen.fill(0);
			} else {
				let i = Number(this.next % BigInt(REPLAY_WINDOW));
				for (let n = Number(skipped); n > 0; n--) {
					this.seen[i >>> 5] &= ~(1 << (i & 31));
					i = (i + 1) % REPLAY_WINDOW;
				}
			}
			this.next = c + 1n;
		}
		const i = Number(c % BigInt(REPLAY_WINDOW));
		this.seen[i >>> 5] |= 1 << (i & 31);
	}
}

export class AeadStream {
	constructor(key) {
		this.key = key;
		this.counter = 0n;
		this.window = new ReplayWindow();
	}
	async seal(plaintext) {
		const nonce = new Uint8Array(12);
		new DataView(nonce.buffer).setBigUint64(4, this.counter++);
		const ct = new Uint8Array(await subtle.encrypt({ name: 'AES-GCM', iv: nonce }, this.key, plaintext));
		return concat(nonce, ct);
	}
	async open(frame) {
		if (frame.length < 28) throw new Error('E2E frame too short');
		const nonce = frame.subarray(0, 12);
		const counter = new DataView(frame.buffer, frame.byteOffset + 4, 8).getBigUint64(0);
		if (!this.window.fresh(counter)) return null;
		const pt = await subtle.decrypt({ name: 'AES-GCM', iv: nonce }, this.key, frame.subarray(12));
		if (!this.window.fresh(counter)) return null;
		this.window.accept(counter);
		return new Uint8Array(pt);
	}
}

export async function runE2EHandshake({ initiatorCode, responderCode, mitmSubstituteKey = false }) {
	const phoneKp = await generateEphemeralKeyPair();
	const desktopKp = await generateEphemeralKeyPair();
	const ni = crypto.getRandomValues(new Uint8Array(16));
	const nr = crypto.getRandomValues(new Uint8Array(16));

	let wireInitiatorPub = phoneKp.publicKeyRaw;
	let wireResponderPub = desktopKp.publicKeyRaw;
	let relayMitmKp = null;

	if (mitmSubstituteKey) {
		// Active relay swaps ephemeral P-256 keys in both directions without knowing connect code.
		relayMitmKp = await generateEphemeralKeyPair();
		wireInitiatorPub = relayMitmKp.publicKeyRaw;
		wireResponderPub = relayMitmKp.publicKeyRaw;
	}

	const desktopKeys = await deriveSessionKeys({
		privateKey: desktopKp.privateKey,
		peerPublicKeyRaw: wireInitiatorPub,
		code: responderCode,
		initiatorPublicKeyRaw: wireInitiatorPub,
		responderPublicKeyRaw: desktopKp.publicKeyRaw,
		initiatorNonce: ni,
		responderNonce: nr,
	});

	let relayForgedCr = desktopKeys.confirmResponder;
	if (mitmSubstituteKey && relayMitmKp) {
		// Relay tries guessing empty/wrong connect code when forging confirm-r to the phone.
		const relayGuess = await deriveSessionKeys({
			privateKey: relayMitmKp.privateKey,
			peerPublicKeyRaw: phoneKp.publicKeyRaw,
			code: 'wrong-relay-guess',
			initiatorPublicKeyRaw: phoneKp.publicKeyRaw,
			responderPublicKeyRaw: wireResponderPub,
			initiatorNonce: ni,
			responderNonce: nr,
		});
		relayForgedCr = relayGuess.confirmResponder;
	}

	const phoneKeys = await deriveSessionKeys({
		privateKey: phoneKp.privateKey,
		peerPublicKeyRaw: wireResponderPub,
		code: initiatorCode,
		initiatorPublicKeyRaw: phoneKp.publicKeyRaw,
		responderPublicKeyRaw: wireResponderPub,
		initiatorNonce: ni,
		responderNonce: nr,
	});

	if (!timingSafeEqual(phoneKeys.confirmResponder, relayForgedCr)) {
		return { ok: false, reason: 'CONFIRM_RESPONDER_MISMATCH' };
	}
	if (!timingSafeEqual(desktopKeys.confirmInitiator, phoneKeys.confirmInitiator)) {
		return { ok: false, reason: 'CONFIRM_INITIATOR_MISMATCH' };
	}
	return { ok: true, phoneKeys, desktopKeys };
}

// ============================================================================
// PART 3: Adversarial Self-Test Suite (13/13 Checks) & CLI
// ============================================================================

async function runSelfTests() {
	const results = [];
	const check = async (name, fn) => {
		const t0 = performance.now();
		await fn();
		results.push({ name, status: 'PASS', ms: Number((performance.now() - t0).toFixed(3)) });
	};

	// 1. Snapshot-clobber blocked when fetchRequestedAt < liveWrite timestamp
	await check('ledger_stale_snapshot_preserves_live_ws_turn', async () => {
		const ledger = new ThreadStateLedger();
		const m1 = { id: 'msg-1', message: { role: 'user', content: 'hi' }, metadata: { slotId: 'slot-1' } };
		const m2 = { id: 'msg-2', message: { role: 'assistant', content: 'streamed reply' }, metadata: { slotId: 'slot-2' } };
		ledger.markLiveWrite('msg-1', 1000);
		ledger.markLiveWrite('msg-2', 1050);
		const prev = { id: 't1', messages: [m1, m2] };
		const staleSnap = { id: 't1', messages: [m1] };
		const res = ledger.reconcileSnapshot(prev, staleSnap, 1020, 1060);
		assert.deepEqual(res.thread.messages.map((m) => m.id), ['msg-1', 'msg-2']);
		assert.equal(res.dropped.length, 0);
	});

	// 2. Cache patch (applyCacheMetadata) updates metadata ONLY, never clobbers messages
	await check('ledger_cache_patch_never_touches_messages', async () => {
		const ledger = new ThreadStateLedger();
		const prev = { id: 't1', isGenerating: true, messages: [{ id: 'm1' }, { id: 'm2' }] };
		const staleCache = { id: 't1', isGenerating: false, messages: [{ id: 'optimistic-1' }] };
		const merged = ledger.applyCacheMetadata(prev, staleCache);
		assert.equal(merged.isGenerating, false);
		assert.deepEqual(merged.messages.map((m) => m.id), ['m1', 'm2']);
	});

	// 3. Authoritative newer server fetch legitimately drops removed message
	await check('ledger_authoritative_newer_fetch_allows_drop', async () => {
		const ledger = new ThreadStateLedger();
		ledger.markLiveWrite('m1', 1000);
		ledger.markLiveWrite('m2', 1010);
		const prev = { id: 't1', messages: [{ id: 'm1' }, { id: 'm2' }] };
		const newerSnap = { id: 't1', messages: [{ id: 'm1' }] };
		const res = ledger.reconcileSnapshot(prev, newerSnap, 1020, 1030);
		assert.deepEqual(res.thread.messages.map((m) => m.id), ['m1']);
		assert.deepEqual(res.dropped, ['m2']);
	});

	// 4. Route-entry precedence blocks stale cache when no live state exists
	await check('ledger_route_entry_blocks_stale_cache_seed', async () => {
		const ledger = new ThreadStateLedger();
		const decision = ledger.decideSnapshotApplication({
			snapshotThreadId: 't1',
			expectedThreadId: 't1',
			fetchRequestedAt: 900,
			entryFence: 1000,
			lastAppliedFetchStamp: undefined,
			hasLiveState: false,
			isNewChatHandshake: false,
		});
		assert.equal(decision, 'block');
	});

	// 5. VanishGuard restores uncredentialed loss in exact positional order
	await check('ledger_vanish_guard_restores_dropped_live_message', async () => {
		const ledger = new ThreadStateLedger();
		ledger.markLiveWrite('u1', 2000);
		ledger.markLiveWrite('a1', 2005);
		ledger.markLiveWrite('u2', 2010);
		const prev = { id: 't1', messages: [{ id: 'u1' }, { id: 'a1' }, { id: 'u2' }] };
		const brokenNext = { id: 't1', messages: [{ id: 'u1' }, { id: 'u2' }] };
		const guarded = ledger.guardTransition(prev, brokenNext, 2020);
		assert.deepEqual(guarded.restored, ['a1']);
		assert.deepEqual(guarded.thread.messages.map((m) => m.id), ['u1', 'a1', 'u2']);
		assert.equal(ledger.vanishAlerts.length, 1);
	});

	// 6. Tombstone and pendingReplacement exempt intentional deletions/retries from VanishGuard
	await check('ledger_tombstone_and_retry_exempt_from_vanish_guard', async () => {
		const ledger = new ThreadStateLedger();
		ledger.markLiveWrite('m-del', 3000);
		ledger.markLiveWrite('m-retry', 3005);
		ledger.addTombstone('m-del', 3010);
		ledger.markPendingReplacement('m-retry', 3010);
		const prev = { id: 't1', messages: [{ id: 'm-keep' }, { id: 'm-del' }, { id: 'm-retry' }] };
		const next = { id: 't1', messages: [{ id: 'm-keep' }] };
		const guarded = ledger.guardTransition(prev, next, 3020);
		assert.equal(guarded.restored.length, 0);
	});

	// 7. PM-012 non-overloaded reason:'reset' preserves retry state while clearing spinner
	await check('pm012_reason_reset_preserves_retry_state', async () => {
		const initial = { isGenerating: true, retryingMessageId: 'msg-9', completionSideEffectsRan: 0 };
		const afterReset = handleThreadGeneratingEvent(initial, { isGenerating: false, reason: 'reset' });
		assert.equal(afterReset.isGenerating, false);
		assert.equal(afterReset.retryingMessageId, 'msg-9');
		assert.equal(afterReset.completionSideEffectsRan, 0);

		const afterRealTurnEnd = handleThreadGeneratingEvent(
			{ ...afterReset, isGenerating: true },
			{ isGenerating: false, reason: 'completed' },
		);
		assert.equal(afterRealTurnEnd.retryingMessageId, null);
		assert.equal(afterRealTurnEnd.completionSideEffectsRan, 1);
	});

	// 8. Routing token is one-way and deterministic for URL addressing
	await check('e2e_routing_token_one_way_deterministic', async () => {
		const code = Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url');
		const rt1 = await deriveRoutingToken(code);
		const rt2 = await deriveRoutingToken(code);
		assert.equal(rt1, rt2);
		assert.notEqual(rt1, code);
		assert.match(rt1, /^[A-Za-z0-9_-]{22}$/);
	});

	// 9. Valid P-256 ECDH + HKDF-SHA256 + AES-256-GCM mutual confirm & bidirectional seal/open
	await check('e2e_valid_handshake_and_bidirectional_aead', async () => {
		const code = Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url');
		const hs = await runE2EHandshake({ initiatorCode: code, responderCode: code });
		assert.equal(hs.ok, true);
		const phoneTx = new AeadStream(hs.phoneKeys.c2s);
		const desktopRx = new AeadStream(hs.desktopKeys.c2s);
		const sealed = await phoneTx.seal(enc.encode('approve: git commit -m "fix ledger"'));
		const opened = await desktopRx.open(sealed);
		assert.equal(dec.decode(opened), 'approve: git commit -m "fix ledger"');
	});

	// 10. Active relay MITM key substitution fails confirm-r check before data frames
	await check('e2e_active_mitm_key_substitution_rejected', async () => {
		const code = Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url');
		const hs = await runE2EHandshake({ initiatorCode: code, responderCode: code, mitmSubstituteKey: true });
		assert.equal(hs.ok, false);
		assert.equal(hs.reason, 'CONFIRM_RESPONDER_MISMATCH');
	});

	// 11. Wrong connect code rejected by HKDF salt mismatch
	await check('e2e_wrong_connect_code_rejected', async () => {
		const hs = await runE2EHandshake({
			initiatorCode: 'valid-256bit-connect-code-alpha',
			responderCode: 'different-256bit-connect-code-beta',
		});
		assert.equal(hs.ok, false);
		assert.equal(hs.reason, 'CONFIRM_RESPONDER_MISMATCH');
	});

	// 12. Sliding 1024-slot replay window drops replayed frames without breaking valid stream
	await check('e2e_replay_window_drops_duplicate_and_stale_frames', async () => {
		const code = Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url');
		const hs = await runE2EHandshake({ initiatorCode: code, responderCode: code });
		assert.equal(hs.ok, true);
		const tx = new AeadStream(hs.phoneKeys.c2s);
		const rx = new AeadStream(hs.desktopKeys.c2s);
		const f0 = await tx.seal(enc.encode('frame-0'));
		const f1 = await tx.seal(enc.encode('frame-1'));
		assert.equal(dec.decode(await rx.open(f0)), 'frame-0');
		assert.equal(await rx.open(f0), null); // replay dropped silently
		assert.equal(dec.decode(await rx.open(f1)), 'frame-1');
	});

	// 13. Fresh frame with tampered AES-GCM tag is rejected before plaintext release
	await check('e2e_tampered_gcm_tag_rejected', async () => {
		const code = Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url');
		const hs = await runE2EHandshake({ initiatorCode: code, responderCode: code });
		assert.equal(hs.ok, true);
		const tx = new AeadStream(hs.phoneKeys.c2s);
		const rx = new AeadStream(hs.desktopKeys.c2s);
		const f0 = await tx.seal(enc.encode('frame-0'));
		const tampered = new Uint8Array(f0);
		tampered[tampered.length - 1] ^= 0xff;
		await assert.rejects(() => rx.open(tampered));
	});

	return results;
}

async function runBenchmark(trials = 25) {
	const handshakeMs = [];
	const sealOpenMs = [];
	const payload = enc.encode(JSON.stringify({ t: 'wmsg', id: 'w-1', s: 'apply patch to ledger.ts' }));
	const code = Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url');

	for (let i = 0; i < trials; i++) {
		const t0 = performance.now();
		const hs = await runE2EHandshake({ initiatorCode: code, responderCode: code });
		handshakeMs.push(performance.now() - t0);
		assert.equal(hs.ok, true);

		const tx = new AeadStream(hs.phoneKeys.c2s);
		const rx = new AeadStream(hs.desktopKeys.c2s);
		const t1 = performance.now();
		const f = await tx.seal(payload);
		const pt = await rx.open(f);
		sealOpenMs.push(performance.now() - t1);
		assert.equal(pt.length, payload.length);
	}

	const stats = (arr) => {
		const sorted = [...arr].sort((a, b) => a - b);
		const pick = (q) => Number(sorted[Math.min(sorted.length - 1, Math.floor((sorted.length - 1) * q))].toFixed(3));
		return { min: pick(0), p50: pick(0.5), p95: pick(0.95), max: pick(1) };
	};
	return { trials, node: process.version, handshake_ms: stats(handshakeMs), aead_seal_open_ms: stats(sealOpenMs) };
}

async function main() {
	const args = process.argv.slice(2);
	if (args.includes('--demo')) {
		const code = Buffer.from(crypto.getRandomValues(new Uint8Array(32))).toString('base64url');
		const routingToken = await deriveRoutingToken(code);
		const valid = await runE2EHandshake({ initiatorCode: code, responderCode: code });
		const mitm = await runE2EHandshake({ initiatorCode: code, responderCode: code, mitmSubstituteKey: true });
		console.log(JSON.stringify({ routingToken, validHandshake: valid.ok, mitmAttempt: mitm }, null, 2));
		return;
	}
	if (args.includes('--benchmark')) {
		const idx = args.indexOf('--trials');
		const trials = idx >= 0 ? Math.max(5, Number(args[idx + 1]) || 25) : 25;
		console.log(JSON.stringify(await runBenchmark(trials), null, 2));
		return;
	}
	// Default / --self-test
	const results = await runSelfTests();
	const passed = results.filter((r) => r.status === 'PASS').length;
	console.log(JSON.stringify({ passed, total: results.length, node: process.version, checks: results }, null, 2));
	if (passed !== results.length) process.exit(1);
}

main().catch((err) => {
	console.error(err);
	process.exit(1);
});
