# HITMAN repository snapshots

This collection covers the January and July 2015 alphas, Beta, HITMAN, Sniper Assassin, HITMAN 2 and HITMAN 3. IDs are zero-based array indexes. Keep these files together when updating the collection because snapshot and set IDs are local to this export.

## Dynamic archives

[Dynamic builds](../dynamic/builds.json) link each server version to a game and its
`resourcePackages`. Each ID in that list selects a filename and resource count from
[dynamic packages](../dynamic/resource_packages.json). Release IDs refer to
[releases.json](../releases.json). When no release record exists, an optional `versionId` points directly to [versions.json](../versions.json). Sniper Assassin server 7.3.446 uses version ID 83, the only cataloged Sniper Assassin game version (1.0.1). This association is based on the game catalog. HITMAN server 6.60.0 and HITMAN 2 server 7.21.0 have no assigned game version.

To find the archives containing a resource, look up its hash in the
[REPO](../dynamic/resources/REPO.json) or [LOCR](../dynamic/resources/LOCR.json) map.
Use the returned ID to select a [package set](../dynamic/resource_package_sets.json).
A build contains the resource if its `resourcePackages` list shares an ID with that set.

To read a dynamic REPO snapshot, find the row in [repositories.json](repositories.json)
whose `dynamicBuildIds` contains the build index. These rows have an empty `sources` array.
Dynamic IDs are separate from regular build and package IDs.

## Regular archive coverage

| Game | REPO links | ORES links |
| --- | ---: | ---: |
| January Alpha | 1 | 0 |
| July Alpha | 2 | 0 |
| Beta | 3 | 12 |
| HITMAN | 111 | 397 |
| Sniper Assassin | 2 | 11 |
| HITMAN 2 | 105 | 377 |
| HITMAN 3 | 347 | 1391 |

Each link identifies a build, package and resource. No ORES records were listed for the alphas or found in the dynamic archives.

HITMAN 2 uses the 105 matching REPO files in `REPO_H2` and `REPO_H2_NEW` and the 377 ORES files in `REPO_H2_NEW`.

## Find a snapshot

[repositories.json](repositories.json) indexes REPO files and [ores.json](ores.json) indexes ORES files. Each row contains the resource hash, SHA-256 of the original extracted file, and a list of sources. Each regular source is a pair of indexes into [builds.json](../builds.json) and [resource_packages.json](../resource_packages.json), in that order. Match both IDs to distinguish content across builds. Identical files share a row.

## Read an entry

Use the first two hexadecimal characters of the entry GUID in uppercase to select a file in [entries](entries/). Each row holds the GUID, a set ID and the entry properties. Look up the set ID in [repository_sets.json](repository_sets.json) to get the indexes of snapshots in repositories.json containing that revision. Restore the ID_ property from the GUID. Original JSON formatting and entry ordering are omitted.

## Resolve an image

Rows in [image_mappings.json](image_mappings.json) contain a normalized image path, target resource hash and set ID. Use [ores_sets.json](ores_sets.json) to find the corresponding indexes in ores.json. Normalize paths to lowercase with forward slashes and remove leading slashes. Check the source build and archive before selecting a mapping. A mapping alone does not establish that an image is available.

Image mappings come from the images/ paths in config.blobs (00858D45F5F9E3CA and 008BC414A1E3294C). Other ORES files are indexed for provenance only. Raw binaries and image files are excluded.
