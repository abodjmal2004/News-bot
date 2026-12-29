# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-29

First community contribution: thanks
[@MakaBaka67](https://github.com/MakaBaka67)!

### Added
- `newsbot --dry-run` fetches the feed once and prints each unique headline with
  its MD5 hash, without touching the database or starting Telegram (#7).

## [1.0.0] - 2026-12-06

First stable release: GraphQL feed polling, duplicate detection, channel and
group broadcast, admin commands and a Docker image.
