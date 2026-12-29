---
title: Releases
description: How STEPSS is versioned, where releases are published, and how to find the version you are running
---

## Where releases are published

Every STEPSS release reaches the package managers of [Windows, macOS, and Debian and Ubuntu](/getting-started/installation/). What changed in each version is in the [Changelog](/resources/changelog/), which **Help**, then **Changelog** (`F2`) also opens.

## What the version number means

A STEPSS version identifies a tested combination of the engines and the bundled test systems. The engines carry their own version numbers, which the status bar shows, so `RAMSES 4.00` inside STEPSS 4.00.1 is expected.

A RAMSES version is `MAJOR.MINOR`, and the release after 4.06 is 4.7. Both parts are whole numbers without leading zeros, so 4.10 comes after 4.9. `MAJOR` changes when existing data files or scripts have to be changed.

RAMSES never has a third number. STEPSS GUI and the Python package `stepss` take the version of the RAMSES they bundle and add a counter to each further release with the same RAMSES: 4.7 and 4.7.1 both carry RAMSES 4.7. Each counts its own releases, so STEPSS GUI 4.7.1 and `stepss` 4.7.1 are not released together.

:::note
PyPI removes leading zeros. RAMSES 4.00 to 4.06 are therefore listed there as `stepss` 4.0 to 4.6, and they are the same releases: `stepss` 4.6 on PyPI carries RAMSES 4.06. From 4.7 on, the number is the same everywhere.
:::

## Finding the version you have

| Where | How |
|---|---|
| STEPSS GUI | **Help**, then **About** (`F4`) |
| `stepss` | `python -c "import stepss; print(stepss.__version__)"` |

The GUI also checks for new releases on startup, and **Help**, then **Check for
updates** (`F3`) asks immediately. Whether it checks at startup is a setting in
the **Tools** menu. [Updating](/getting-started/updating/) gives the commands for
each platform.

## Which version this site documents

The current release only, shown beside the GitHub icon at the top of every page. To find what changed between releases, read the [Changelog](/resources/changelog/).

## See Also

- [Installation](/getting-started/installation/), the installers and package managers
- [Updating](/getting-started/updating/), the update commands for each platform
- [Migrating to 4.00](/resources/migrating-4-00/), model names removed in RAMSES 4.00
- [Repositories](/resources/repositories/), the public source repositories
- [License](/getting-started/license/), the terms each component is released under
