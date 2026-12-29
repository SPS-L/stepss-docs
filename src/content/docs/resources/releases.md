---
title: Releases
description: What the STEPSS version numbers mean and how to find the version you are running
---

## What the version number means

STEPSS takes the version of the RAMSES engine it contains. A third number counts the updates of STEPSS with the same engine: 4.7 and 4.7.1 both contain RAMSES 4.7. Version 4.10 comes after 4.9.

When the first number changes, existing data files or scripts have to be changed. See [Migrating to 4.00](/resources/migrating-4-00/).

STEPSS GUI and the Python package `stepss` are updated separately, so their third numbers can differ.

## Finding the version you have

| Where | How |
|---|---|
| STEPSS GUI | **Help**, then **About** (`F4`) |
| `stepss` | `python -c "import stepss; print(stepss.__version__)"` |

## See Also

- [Changelog](/resources/changelog/), what changed in each version
- [Updating](/getting-started/updating/), the update commands for each platform
