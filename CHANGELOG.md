# Changelog

## v0.0.7 - confirmed masternode test payments

### Fixed
- Confirm all eight test payments before exporting the masternode network ([#8](https://github.com/dashpay/regtest-blockchain/pull/8) by @ZocoLini). Each payment has two confirmations at height 406.

### Assets
- `regtest-mn.tar.gz` contains a fresh Dash Core 24.0.5 network with eight completed DKG cycles. The wallet, masternodes and block hashes differ from v0.0.6. Use all five node directories and `network.json` from the same archive.
- `regtest-200.tar.gz` and `regtest-40000.tar.gz` are identical to the v0.0.6 archives.

[Full changelog](https://github.com/dashpay/regtest-blockchain/compare/v0.0.6...v0.0.7)

## v0.0.6 - fixtures for Dash Core 24

### Changed
- run CI and the generators with Dash Core 24.0.5 ([#7](https://github.com/dashpay/regtest-blockchain/pull/7)) @xdustinface
- create legacy wallets explicitly, since Dash Core 24 creates descriptor wallets by default and `dumphdinfo` reads only legacy ones ([#7](https://github.com/dashpay/regtest-blockchain/pull/7)) @xdustinface
- stop enabling `SPORK_3_INSTANTSEND_BLOCK_FILTERING` in the masternode generator, Dash Core 24 removed it and always filters ([#7](https://github.com/dashpay/regtest-blockchain/pull/7)) @xdustinface

### Assets
- `regtest-40000.tar.gz`, `regtest-200.tar.gz` and `regtest-mn.tar.gz` carry the same chains, wallets and masternode network as v0.0.5, compacted with Dash Core 24.0.5
- Dash Core 24 discards a spork cache written by an older version, so the `regtest-mn` nodes hold no sporks. Sign them again with the spork key from `network.json`

**Full Changelog**: https://github.com/dashpay/regtest-blockchain/compare/v0.0.5...v0.0.6

## v0.0.5 - compacted fixtures

### Changed
- compact the LevelDB write-ahead logs of every datadir into table files, so dashd no longer replays about 11 MB of logs on every start of `regtest-40000` ([#6](https://github.com/dashpay/regtest-blockchain/pull/6)) @xdustinface
- remove `debug.log` and the macOS `._*` AppleDouble files from the archives ([#6](https://github.com/dashpay/regtest-blockchain/pull/6)) @xdustinface
- stop dashd cleanly before copying the datadir in `generate.py` instead of copying after a timed out stop ([#6](https://github.com/dashpay/regtest-blockchain/pull/6)) @xdustinface
- run CI with Dash Core 23.1.0 ([#6](https://github.com/dashpay/regtest-blockchain/pull/6)) @xdustinface

### Added
- `compact.py` and `package.py` to compact exported datasets and build release archives, and compaction at the end of both generators ([#6](https://github.com/dashpay/regtest-blockchain/pull/6)) @xdustinface

### Assets
- `regtest-40000.tar.gz`, `regtest-200.tar.gz` and `regtest-mn.tar.gz` carry the same chains, wallets and masternode network as v0.0.4, compacted with Dash Core 23.1.0

**Full Changelog**: https://github.com/dashpay/regtest-blockchain/compare/v0.0.4...v0.0.5

## v0.0.4 - masternode network generator

### Added
- masternode network generator producing real DIP-0024 rotating quorums for SPV masternode-list-sync integration tests ([#4](https://github.com/dashpay/regtest-blockchain/pull/4)) @xdustinface

### Assets
- `regtest-mn.tar.gz` — 4-masternode network with 8 successfully-mined DKG cycles (`llmq_test` + `llmq_test_dip0024`)
- `regtest-40000.tar.gz` — full 40K-block chain (unchanged from v0.0.3)
- `regtest-200.tar.gz` — minimal 200-block chain (unchanged from v0.0.3)

**Full Changelog**: https://github.com/dashpay/regtest-blockchain/compare/v0.0.3...v0.0.4

## v0.0.3 - add minimal 200-block test data

### Added
- `regtest-200.tar.gz` minimal 200-block chain (~1.7MB) with two wallets (`default` + `wallet`), sufficient for mempool and basic sync tests

### Assets
- `regtest-40000.tar.gz` — full 40K-block chain (unchanged from v0.0.2)
- `regtest-200.tar.gz` — minimal 200-block chain

**Full Changelog**: https://github.com/dashpay/regtest-blockchain/compare/v0.0.2...v0.0.3

## v0.0.2 - initial SPV integration tests

### Changed
- improve the generator ([#1](https://github.com/dashpay/regtest-blockchain/pull/1)) @xdustinface

### Added
- implement unit and Integration tests for the generator ([#1](https://github.com/dashpay/regtest-blockchain/pull/1)) @xdustinface
- add `pre-commit` and Github actions for basic CI ([#2](https://github.com/dashpay/regtest-blockchain/pull/2)) @xdustinface

**Full Changelog**: https://github.com/dashpay/regtest-blockchain/compare/v0.0.1...v0.0.2

## v0.0.1 - Initial test release
