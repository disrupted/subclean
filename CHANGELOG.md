# Changelog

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
