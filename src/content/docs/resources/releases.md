---
title: Releases
description: How STEPSS is versioned, where releases are published, and how to find the version you are running
---

## Where releases are published

Every STEPSS release is published on GitHub, with its changelog and its
installers:

**[github.com/SPS-L/stepss-java-ui/releases](https://github.com/SPS-L/stepss-java-ui/releases)**

The changelog is also in the application: **Help**, then **Changelog** (`F2`).

## What the version number means

A STEPSS version identifies a tested combination of the engines and the bundled test systems. The engines carry their own version numbers, which the status bar shows, so `RAMSES 4.00` inside STEPSS 4.00.1 is expected.

A `stepss` version is the bundled RAMSES version, followed by a counter when `stepss` is released again without a new RAMSES: `4.00` and `4.00.1` both carry RAMSES 4.00.

## Finding the version you have

| Where | How |
|---|---|
| STEPSS GUI | **Help**, then **About** (`F4`) |
| `stepss` | `python -c "import stepss; print(stepss.__version__)"` |

The GUI also checks for new releases on startup, and **Help**, then **Check for
updates** (`F3`) asks immediately. Whether it checks at startup is a setting in
the **Tools** menu.

## Which version this site documents

The current release only, shown beside the GitHub icon at the top of every page. To find what changed between releases, read the changelog.

## See Also

- [Installation](/getting-started/installation/), the installers and package managers
- [Migrating to 4.00](/resources/migrating-4-00/), model names removed in RAMSES 4.00
- [Repositories](/resources/repositories/), the public source repositories
- [License](/getting-started/license/), the terms each component is released under
