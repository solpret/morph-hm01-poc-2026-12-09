# H-M-01 PoC FORK — RINGKASAN HASIL (9 Des 2026)

**Vonis PoC: CONFIRM.** Second opinion min-2: **2–0 CONFIRM**
(NIM Nemotron-3-Ultra + Cohere Command A+; Groq tidak dipakai).

## Run
| | run1 | run2-g1 (repeat) |
|---|---|---|
| Run ID | 48216437028 | 48216574001 |
| Fork blok (latest−32) | 26589731 | 26589736 |
| RPC | https://ethereum.publicnode.com | sama |
| Basefee blok fork | 132.787.810 wei | 119.778.391 wei |
| Hasil | 2 passed, 0 failed | 2 passed, 0 failed |
| Repo commit | a44f558 | a44f558 (sama) |

## Yang terbukti (kedua run identik kecuali basefee)
- Test 1 — pesan NYATA mainnet (deposit 3,5 ETH, nonce 27789, tx
  `0x71027479…`): attacker EOA sembarang replay 3× `_newGasLimit=30.000`
  → `replayStates.times` 0→3; replay ke-4 revert `"Exceed maximum replay times"`
  (attacker gas rendah DAN relayer gas asli 398.392); saldo messenger TAK
  BERUBAH 4.315,280531770030001285 ETH; `dropMessage(bytes32)` revert.
- Test 2 — deposit SEGAR 1 ETH di fork (nonce 27796): replay 3× → replay
  victim gas penuh revert; deposit tetap escrow (+1 ETH).

## Biaya penyerang (terukur)
- Fee replay: 30.000.000.000 wei/replay ×3 = 90.000.000.000 wei.
- Gas L1: 217.883 + 200.782 + 200.782 = **619.447 gas** (identik kedua run).
- run1 total: 82.345.010.541.070 wei = **0,000082345 ETH** (≈ $0,12 @ ETH $1.417,88).
- run2 total: 74.286.364.969.777 wei = **0,000074286 ETH** (≈ $0,11).
- Skala aritmetik (bukan terukur): 1 gwei → 0,000619537 ETH (≈ $0,88);
  20 gwei → 0,01238903 ETH (≈ $17,57).
- Dana terkunci: 3,5 ETH (≈ $4.962,58) + 1 ETH test-2.

## Koreksi kecil atas teks SO (tidak mengubah vonis)
- NIM menulis fee "masuk ke messenger" — tepatnya fee masuk ke **feeVault**
  (terlihat di trace: `0xB822319ab7848b7cC4537c8409e50f85BFb04377`), bukan
  messenger. Tetap biaya yang keluar dari dompet penyerang dan tak bisa
  ditarik permissionless.
- Cohere menulis "30.000 gas × basefee" — yang benar: 30.000 adalah
  `_newGasLimit` L2; gas L1 terukur adalah 619.447 gas. Total yang dikutip
  Cohere (619.447 gas) sudah benar.

## Batas jujur (dinyatakan di brief SO, diterima kedua model)
1. Fork L1 tidak mengeksekusi L2 — OOG sisi L2 BY CONSTRUCTION.
2. `msg.value` didanai dari saldo kontrak test (prank mengubah sender,
   bukan sumber value); sender yang dilihat messenger = attacker EOA.
3. Gas L1 terukur sudah termasuk overhead frame test ~2,6k gas/panggilan.
4. Status eksekusi L2 pesan nyata tidak diverifikasi (irrelevan untuk
   bukti exhaustion L1).

## Perjalanan run1 (untuk audit)
- Percobaan 1 (ID 48215731363): gagal kompilasi — checksum EIP-55 dua
  literal alamat. Diperbaiki.
- Percobaan 2 (ID 48215863369): gagal kompilasi — "Stack too deep" di
  decode log test 2. Diekstrak ke helper `_findFreshDeposit`.
- Percobaan 3 (ID 48215993861): kompilasi OK; test 2 PASS; test 1 FAIL
  "Provided message has not been enqueued" — akar: `MSG_TO` salah
  (`...0007` L2 messenger; yang benar `...0006` L2ETHGateway, terverifikasi
  dari `topics[2]` log). Diperbaiki.
- Percobaan 4 (ID 48216437028 = run1): 2 PASS. Lalu run2-g1 (ID
  48216574001): 2 PASS, angka identik.
- Satu temuan sampingan saat debug: literal `_message` sempat 163 byte
  (kata amount 60 hex char); diganti salinan eksak 164 byte dari log +
  verifikasi programatik (hash cocok `0xcf7a…`).

## Berkas
- `test/HM01ReplayExhaustion.t.sol`, `.github/workflows/poc.yml`,
  `foundry.toml`, `README.md`
- `runs/run1/hm01-poc-run1/poc-run.log` + `runs/run1-gh-log.txt`
- `runs/run2-g1/hm01-poc-run2-g1/poc-run.log` + `runs/run2-g1-gh-log.txt`
- `so-brief.md`, `so-nim.txt`, `so-cohere.txt`, `run_so.py`
