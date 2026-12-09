# Morph H-M-01 — Replay-Exhaustion PoC (fork)

**Temuan:** pesan L1→L2 yang gagal bisa di-replay 3× oleh SIAPA PUN dengan gas
rendah → budget habis → pesan tak bisa di-replay lagi → deposit terkunci di
gateway L1. Satu-satunya jalan pulang: owner menaikkan `maxReplayTimes`.

**Mekanisme (terverifikasi di HEAD `b65aae41`, 3 Des 2026):**
- `L1CrossDomainMessenger.replayMessage` L175–183: `external payable`,
  `whenNotPaused notInExecution` — TANPA pembatasan caller, tanpa
  `require(msg.sender == _from)`; `_from` hanya parameter bebas (L190).
- `maxReplayTimes = 3` (L54, L93, ditegakkan L226:
  `require(_replayState.times < maxReplayTimes, "Exceed maximum replay times")`).
  `updateMaxReplayTimes` onlyOwner (L263–268).
- `_newGasLimit` (L181) TANPA floor: hanya dipakai estimasi fee (L198) +
  `appendCrossDomainMessage` (L209); gas awal tidak disimpan.
- TIDAK ADA `function dropMessage` di repo mana pun; `__isL1MessageDropped`
  tidak pernah ditulis; `onDropMessage` di semua gateway adalah kode mati.

## PoC

Foundry fork test (`test/HM01ReplayExhaustion.t.sol`) terhadap kontrak Morph
yang SUDAH TER-DEPLOY di Ethereum mainnet — tanpa mock, tanpa redeploy:

- Messenger L1: `0xdc71366effa760804dcfc3edf87fa2a6f1623304`
  (live: `maxReplayTimes()=3`, `messageQueue()=0x3931ade842f5bb8763164bdd81e5361dce6cc1ef`)
- Pesan nyata: deposit 3,5 ETH via `L1ETHGateway`
  (`0x1c1ffb5828c3a48b54e8910f1c75256a498ade68`), tx
  `0x71027479818345e70050791cd74f8df389e9332f630f3644bdcd82d8c2c6bbb3`,
  blok 26549345, `SentMessage` nonce 27789, gasLimit asli 398.392.
  Hash `0xcf7a541d36fe2c8740fb84963acad1297afa9f1a5f47de43cd65275640c47902`
  — `messageSendTimestamp` live > 0 (encoding terverifikasi cocok dengan
  kontrak), `replayStates.times = 0` (belum pernah di-replay).
- Test 1: attacker (EOA sembarang, bukan victim/owner) replay 3× dengan
  `_newGasLimit = 30.000` → `times` 0→3 → replay ke-4 revert
  "Exceed maximum replay times" (attacker gas rendah DAN relayer dengan gas
  asli 398.392) → saldo messenger tak berubah (3,5 ETH tetap escrow) →
  `dropMessage(bytes32)` revert (selektor tak ada).
- Test 2: deposit segar 1 ETH via gateway di fork → replay 3× → replay
  victim revert → deposit tetap escrow.

**Batas jujur:** fork L1 tidak mengeksekusi L2 — OOG di sisi L2 adalah BY
CONSTRUCTION (30.000 gas vs 398.392 gas asli; `finalizeDepositETH` butuh jauh
lebih dari 30k gas). Yang dibuktikan di fork adalah exhaustion di sisi L1 —
itulah klaim intinya.

**Biaya penyerang:** diukur dari PoC — `3 × fee replay + 3 × gas × basefee`
blok fork (angka di log run).

## Venue

GitHub Actions (`workflow_dispatch`, `poc.yml`). Codespace kuota 100% sampai
reset 1 Jan 2027 (preseden H-M-21). Fork block = latest−32 saat run. Tidak ada
dana mainnet yang bergerak — semua perubahan state hanya di salinan fork.
