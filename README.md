# Hitman-Metadata

Historical archive and release data for [HitmanDB](https://hitmandb.glaciermodding.org/).
Use it to find which game builds contain a resource, compare archive contents between updates,
or connect an RPKG filename to a location.

[HashSearch](https://github.com/glacier-modding/HashSearch) combines this metadata with
resource paths from [Hitman-Hashes](https://github.com/glacier-modding/Hitman-Hashes)
to build the SQLite database that powers the [HitmanDB API](https://glaciermodding.org/docs/hitmandb/api/).

## Supported games

| Game key | Game |
| --- | --- |
| `alphaJan2015` | January Alpha (2015) |
| `alphaJuly2015` | July Alpha (2015) |
| `beta` | HITMAN Beta (2016) |
| `h1` | HITMAN (2016) |
| `sa` | HITMAN Sniper Assassin (2018) |
| `h2` | HITMAN 2 (2018) |
| `h3` | HITMAN 3 (2021) / World of Assassination |

## How the files fit together

IDs that reference JSON arrays are **zero-based indexes**. Storefront identifiers such as Steam
depot and manifest IDs are external values. Keep manifest IDs as strings to preserve every digit.

| File | Contents |
| --- | --- |
| [resources/](resources/) | One JSON object per resource type. Each 16-digit uppercase hexadecimal hash maps to a resource package set ID. |
| [resources/DEL.json](resources/DEL.json) | Explicit deletion records keyed by hash. The deletion record does not identify the original resource type. |
| [resource_package_sets.json](resource_package_sets.json) | Lists of package IDs shared by resources with identical archive membership. |
| [resource_packages.json](resource_packages.json) | Each archive snapshot is stored as `[chunkId, resourceCount, deletionCount]`. Multiple snapshots can share a filename. |
| [chunks.json](chunks.json) | Archive filenames and the location keys used to look them up. |
| [locations.json](locations.json) | Location names, internal names, codenames and optional parent or depot information, keyed by game and location key. |
| [builds.json](builds.json) | Build records with a `versionId`, package IDs in `resourcePackages`, optional `releaseIds` and identifiers specific to the source. |
| [versions.json](versions.json) | Game and executable version, with an optional build variant. The version can be `null` when unknown. |
| [releases.json](releases.json) | Release versions, dates, prerelease or hotfix variants and optional links to Elusive Targets. |
| [elusive_targets.json](elusive_targets.json) | Target names, codenames and locations referenced by `elusiveTargetIds` in releases. |

A single build can appear in multiple releases when an archive stays unchanged across updates.
Use `releaseIds` to find those releases. A missing hash in a patch alone does not establish that
the resource was deleted. Check the explicit deletion records in `DEL.json`.

## Repository and dynamic archives

[Repository data](repository/README.md) covers all seven games. The export contains 68 regular
and 52 dynamic REPO snapshots, 211 ORES snapshots and 17,841 distinct entry GUIDs.
Identical snapshots share a record across builds.

| File | Contents |
| --- | --- |
| [dynamic/builds.json](dynamic/builds.json) | Game, server version, release associations and dynamic package IDs for each server build. |
| [dynamic/resource_packages.json](dynamic/resource_packages.json) | Each archive snapshot is stored as `[filename, resourceCount]`. |
| [dynamic/resource_package_sets.json](dynamic/resource_package_sets.json) | Deduplicated lists of dynamic package IDs in ascending order. |
| [dynamic/resources/](dynamic/resources/) | Per-type hash maps for [LOCR](dynamic/resources/LOCR.json) and [REPO](dynamic/resources/REPO.json). Each value is a dynamic package set ID. |
| [repository/repositories.json](repository/repositories.json) | REPO snapshots and their regular or dynamic sources. |
| [repository/entries/](repository/entries/) | Entry revisions by GUID prefix. Each revision links to a [repository set](repository/repository_sets.json). |
| [repository/ores.json](repository/ores.json) | ORES snapshots and their build and package IDs. |
| [repository/image_mappings.json](repository/image_mappings.json) | Image paths, target hashes and [ORES set IDs](repository/ores_sets.json). |

For a regular snapshot, follow each source pair to a build and a resource package.
For a dynamic snapshot, follow `dynamicBuildIds` to [dynamic/builds.json](dynamic/builds.json).
Each build lists its archives in `resourcePackages`. Dynamic build, package and set IDs
are zero-based indexes local to their respective arrays under `dynamic/`. Always follow
the package list, even when a build has only one archive. If `releaseIds` is empty, use the optional `versionId` to look up the game version
in [versions.json](versions.json). Without either association, display only the server version.

To find an entry, open the shard named after the first two hexadecimal digits of its GUID
in uppercase. Use the rowâ€™s set ID to look up the snapshots containing that revision.
The [format guide](repository/README.md) explains how to restore the entry and resolve images.

## Example lookup

To locate `003B993A25498AE6.AIBB`, start in [resources/AIBB.json](resources/AIBB.json).

1. The hash maps to set `3911`, which contains package IDs `539`, `554` and `662`.
2. Package `539` is `[82, 505, 0]`. Chunk `82` is `dlc12patch4.rpkg` with location key `dlc12`.
3. Build `622` lists package `539`. Its version record identifies the game as `h2`, and release `99` identifies version `2.72.0` (hotfix 5).
4. Looking up `locations["h2"]["dlc12"]` gives Isle of SgÃ il.

Run this Python example from the repository root to list all three archive snapshots.

```python
import json
from pathlib import Path


def load(name):
    return json.loads(Path(name + ".json").read_text(encoding="utf-8"))


set_id = load("resources/AIBB")["003B993A25498AE6"]
package_ids = load("resource_package_sets")[set_id]
packages = load("resource_packages")
chunks = load("chunks")

for package_id in package_ids:
    chunk_id, resources, deletions = packages[package_id]
    print(package_id, chunks[chunk_id]["name"], resources, deletions)
```

## Updating the metadata

- For a location or codename correction, edit the relevant game and key in `locations.json`.
- Correct resource paths in Hitman-Hashes. For dynamic membership changes, update the type map and package sets under `dynamic/` and verify the affected archive counts.
- Preserve array indexes when editing existing records. If you reorder or remove entries, update every reference to the affected IDs.
- When adding archive snapshots, reuse identical package sets and verify both resource and deletion counts.

### Validate repository data

From the repository root, run the following command with Python 3.9 or later.
It checks regular and dynamic membership, release links, entry shards and image mapping IDs
using only the JSON files. It cannot verify original archive contents.

```sh
python scripts/validate_repository.py
```

### Validate regular archive totals with HashSearch

Place the three repositories in sibling directories named `Hitman-Metadata`, `Hitman-Hashes` and
`HashSearch`. From the **HashSearch** directory, run the database builder with Python 3.9 or later.

```sh
python build_database.py --metadata ../Hitman-Metadata --hashes ../Hitman-Hashes --output metadata-check.db
```

The builder checks regular archive totals and SQLite integrity. The separate validator above covers the repository and dynamic data. Keep the generated database out of Git.
To publish updated metadata on HitmanDB, rebuild and redeploy HashSearch with the updated data.
