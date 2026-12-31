# Changelog

## [0.7.3](https://github.com/disrupted/subclean/compare/v0.7.2...v0.7.3) (2026-12-31)


### Bug Fixes

* keep dialogue that looks like a speaker name ([#311](https://github.com/disrupted/subclean/issues/311)) ([4b0bcb6](https://github.com/disrupted/subclean/commit/4b0bcb610c17f10bca4b923691ff462bd8aa4ff3))
* remove speaker names after any sound label ([#310](https://github.com/disrupted/subclean/issues/310)) ([78aa742](https://github.com/disrupted/subclean/commit/78aa74223c93540e868557627f6974255d5078a9))

## [0.7.2](https://github.com/disrupted/subclean/compare/v0.7.1...v0.7.2) (2026-12-31)


### Bug Fixes

* keep dialogue between sound labels ([#308](https://github.com/disrupted/subclean/issues/308)) ([e68064f](https://github.com/disrupted/subclean/commit/e68064f98e9ba93e1d6458392089da862cc3d907))

## [0.7.1](https://github.com/disrupted/subclean/compare/v0.7.0...v0.7.1) (2026-12-31)


### Bug Fixes

* keep dialogue and censored words in lines with asterisks ([#304](https://github.com/disrupted/subclean/issues/304)) ([2f16b2c](https://github.com/disrupted/subclean/commit/2f16b2cc8aceb483dedd9947a835016b40be38fc))
* remove overly broad blacklist patterns ([#305](https://github.com/disrupted/subclean/issues/305)) ([4f27a3d](https://github.com/disrupted/subclean/commit/4f27a3d2369a232623b56d8be552c7881266134f))

## [0.7.0](https://github.com/disrupted/subclean/compare/v0.6.0...v0.7.0) (2026-12-31)


### ⚠ BREAKING CHANGES

* `--regex` is renamed to `--blacklist-regex` and no longer matches style tags. The `Style` processor is removed. Style tags are normalized when saving.

### Features

* parse style tags instead of matching them with regexes ([#303](https://github.com/disrupted/subclean/issues/303)) ([7d71b11](https://github.com/disrupted/subclean/commit/7d71b113df9c1cfb21d9d74341ed8326129d6306))
* remove matching subtitle text with --sdh-regex ([#301](https://github.com/disrupted/subclean/issues/301)) ([edd3132](https://github.com/disrupted/subclean/commit/edd31320489176bc172c4de444909988532739a6))

## [0.6.0](https://github.com/disrupted/subclean/compare/v0.5.0...v0.6.0) (2026-11-11)


### Features

* **subdiff:** strip timing in addition to section index ([89cb8a4](https://github.com/disrupted/subclean/commit/89cb8a4020f3c93961213c0435204a5482c0f7ce))


### Bug Fixes

* preserve space before decimal ([dca2ddb](https://github.com/disrupted/subclean/commit/dca2ddb14c10ae9c7cf7a032fe110c3ccb80788f))
