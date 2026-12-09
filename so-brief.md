# SO BRIEF — Morph H-M-01 PoC FORK (replay-exhaustion), vonis atas HASIL PoC

## Yang dibuktikan PoC (Foundry fork test, GitHub Actions, 9 Des 2026)
Repo PoC: `solpret/morph-hm01-poc-2026-12-09` (test
`test/HM01ReplayExhaustion.t.sol`, workflow `.github/workflows/poc.yml`).
Dua run independen, HASIL IDENTIK (gate repeatability lolos):
- run1 (ID 48216437028): fork blok 26589731, basefee 132.787.810 wei — 2 passed, 0 failed.
- run2-g1 (ID 48216574001): fork blok 26589736, basefee 119.778.391 wei — 2 passed, 0 failed.

Test memakai kontrak Morph yang SUDAH TER-DEPLOY di Ethereum mainnet (tanpa
mock, tanpa redeploy): L1CrossDomainMessenger
`0xDc71366EFFA760804DCFC3EDF87fa2A6f1623304` (live: `maxReplayTimes()=3`,
`messageQueue()=0x3931Ade842F5BB8763164bDd81E5361DcE6cC1EF`).

### Test 1 — pesan NYATA mainnet (deposit 3,5 ETH)
- Pesan: deposit via L1ETHGateway `0x1C1Ffb5828c3A48B54E8910F1c75256a498aDE68`,
  tx `0x71027479818345e70050791cd74f8df389e9332f630f3644bdcd82d8c2c6bbb3`,
  blok 26549345, `SentMessage` nonce 27789, gasLimit asli 398.392,
  target L2ETHGateway `0x5300000000000000000000000000000000000006`,
  `_message` = `finalizeDepositETH(receiver, receiver, 3.5 ether, 0x)` 164 byte.
  Hash `0xcf7a541d36fe2c8740fb84963acad1297afa9f1a5f47de43cd65275640c47902`
  — `messageSendTimestamp` live > 0, `replayStates.times = 0` sebelum PoC.
- Attacker = EOA sembarang (bukan victim/owner) memanggil `replayMessage`
  3× dengan `_newGasLimit = 30.000` → `replayStates.times` 0→1→2→3;
  `nextCrossDomainMessageIndex` naik 3.
- Replay ke-4 revert `"Exceed maximum replay times"` — DUA KALI dibuktikan:
  (a) attacker dengan gas rendah, (b) relayer lain dengan gas ASLI 398.392.
- Saldo messenger TAK BERUBAH: 4.315,280531770030001285 ETH sebelum dan
  sesudah (3,5 ETH tetap escrow di messenger).
- `__isL1MessageDropped(hash)` = false; panggilan low-level
  `dropMessage(bytes32)` ke messenger REVERT (selektor tak ada).
- Biaya penyerang TERUKUR run1: fee replay 30.000.000.000 wei (3e10) per
  replay ×3 = 90.000.000.000 wei; gas L1 terpakai 217.883 + 200.782 + 200.782
  = 619.447 gas; biaya gas pada basefee blok fork 82.255.010.541.070 wei;
  TOTAL 82.345.010.541.070 wei = 0,000082345 ETH (≈ $0,12 pada ETH $1.417,88).
  Run2: total 74.286.364.969.777 wei = 0,000074286 ETH (beda hanya basefee).
  Skala aritmetik (bukan terukur): pada 1 gwei → 0,000619537 ETH; pada 20
  gwei → 0,01238903 ETH.

### Test 2 — deposit SEGAR di fork (alur pengguna lengkap)
- Victim deposit 1 ETH via gateway di fork (fee 398.392.000.000 wei) →
  `SentMessage` nonce 27796 ter-decode dari log → hash dihitung di-test →
  attacker replay 3× gas rendah → `times` 0→3 → replay victim dengan gas
  penuh revert `"Exceed maximum replay times"` → saldo messenger tetap
  +1 ETH (deposit tidak bergerak).

## Mekanisme kode (HEAD b65aae41, 3 Des 2026 — sudah diverifikasi)
- `replayMessage` L175–183: `external payable`, tanpa pembatasan caller,
  tanpa `require(msg.sender == _from)`; `_from` parameter bebas.
- `maxReplayTimes = 3`, ditegakkan L226; `updateMaxReplayTimes` onlyOwner.
- `_newGasLimit` tanpa floor; gas awal tidak disimpan.
- TIDAK ADA `dropMessage` di repo; `__isL1MessageDropped` tak pernah ditulis.

## Batas jujur PoC (dinyatakan sendiri oleh pekerja)
1. Fork L1 tidak mengeksekusi L2 — OOG di sisi L2 adalah BY CONSTRUCTION
   (30.000 gas vs 398.392 gas asli; `finalizeDepositETH` butuh jauh lebih
   dari 30k gas). Yang dibuktikan di fork adalah exhaustion di sisi L1.
2. `msg.value` dalam harness didanai dari saldo kontrak test (Foundry prank
   mengubah `msg.sender`, bukan sumber value); sender yang dilihat messenger
   ADALAH attacker EOA yang di-prank. Fee + gas diukur persis seperti yang
   ditagih messenger.
3. Gas L1 terukur mencakup pemanggilan dari frame test (overhead ~2,6k gas
   per panggilan sudah termasuk di angka 200.782/217.883 — bukan dipisah).
4. Pesan nyata yang dipakai SUDAH dieksekusi sukses di L2 sebelumnya atau
   belum — TIDAK DIVERIFIKASI dari sisi L2; tidak relevan untuk bukti
   exhaustion L1 (replay menelan jatah apa pun status eksekusi L2-nya).

## Pertanyaan (jawab singkat, beri vonis + alasan)
1. Apakah PoC ini MEMBUKTIKAN klaim inti: (a) replay permissionless,
   (b) 3 replay gas-rendah menghabiskan jatah, (c) replay ke-4 revert,
   (d) deposit terkunci tanpa jalur refund permissionless? Bila ada celah
   pada (a)–(d), sebutkan persis di mana.
2. Apakah kuantifikasi biaya penyerang sahih? Koreksi bila ada kesalahan
   hitung/angka.
3. Apakah batas (1)–(4) di atas melemahkan vonis CONFIRM menjadi GUGUR atau
   [U]? Bila ya, apa yang masih harus dibuktikan?
4. Vonis akhir atas HASIL PoC: CONFIRM / GUGUR / [U] — dengan satu kalimat alasan.
