"""Check repository snapshot links and dynamic archives using only the exported JSON."""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


def lookup(rows, index, label):
    check(type(index) is int and 0 <= index < len(rows), f"Invalid {label} ID {index}")
    return rows[index]


def regular_links():
    packages = load("resource_packages")
    sets = load("resource_package_sets")
    builds = defaultdict(list)
    for i, build in enumerate(load("builds")):
        for package in build["resourcePackages"]:
            lookup(packages, package, "package")
            builds[package].append(i)

    expected = Counter()
    for kind in ("REPO", "ORES"):
        for key, group in load("resources/" + kind).items():
            for package in lookup(sets, group, "package set"):
                for build in builds[package]:
                    expected[kind, key, build, package] += 1
    return expected


def check_dynamic(repositories):
    builds = load("dynamic/builds")
    packages = load("dynamic/resource_packages")
    groups = load("dynamic/resource_package_sets")
    releases = load("releases")
    versions = load("versions")
    owners = defaultdict(list)
    for i, build in enumerate(builds):
        ids = build["resourcePackages"]
        check(ids and len(ids) == len(set(ids)), f"Invalid package list for dynamic build {i}")
        for package in ids:
            lookup(packages, package, "dynamic package")
            owners[package].append(i)
        if "versionId" in build:
            version = lookup(versions, build["versionId"], "version")
            check(version["game"] == build["game"], f"Wrong game for dynamic build {i}")
        for j in build["releaseIds"]:
            release = lookup(releases, j, "release")
            check(release["game"] == build["game"], f"Wrong game for release {j}")

    seen = set()
    for i, group in enumerate(groups):
        check(group and group == sorted(set(group)), f"Invalid dynamic package set {i}")
        check(tuple(group) not in seen, f"Duplicate dynamic package set {i}")
        seen.add(tuple(group))
        for package in group:
            lookup(packages, package, "dynamic package")

    counts = Counter()
    links = set()
    used = set()
    for file in sorted((ROOT / "dynamic/resources").glob("*.json")):
        for key, group in load("dynamic/resources/" + file.stem).items():
            check(re.fullmatch("[0-9A-F]{16}", key), f"Invalid hash in {file.name}")
            for package in lookup(groups, group, "dynamic package set"):
                counts[package] += 1
                if file.stem == "REPO":
                    links.update((key, i) for i in owners[package])
            used.add(group)

    check(used == set(range(len(groups))), "Unused dynamic package sets")
    for i, (name, count) in enumerate(packages):
        check(owners[i], f"Unreferenced dynamic package {i}")
        check(name.endswith(".rpkg"), f"Invalid dynamic archive name {name}")
        check(type(count) is int and counts[i] == count, f"Dynamic package {i} count mismatch")

    actual = Counter((row["hash"], i) for row in repositories
                     for i in row.get("dynamicBuildIds", []))
    check(actual == Counter(links), "Dynamic REPO membership mismatch")
    return len(builds)


def check_sets(name, snapshots):
    groups = load("repository/" + name)
    for i, group in enumerate(groups):
        check(group and len(group) == len(set(group)), f"Empty or repeated IDs in {name} {i}")
        for j in group:
            lookup(snapshots, j, name)
    return groups


def main():
    repositories = load("repository/repositories")
    ores = load("repository/ores")
    actual = Counter()
    for kind, snapshots in (("REPO", repositories), ("ORES", ores)):
        for row in snapshots:
            check(re.fullmatch("[0-9a-f]{64}", row["sha256"]), f"Invalid digest in {kind}")
            check(row["sources"] or row.get("dynamicBuildIds"), f"Missing source in {kind}")
            for build, package in row["sources"]:
                actual[kind, row["hash"], build, package] += 1
    expected = regular_links()
    check(actual == expected, f"Missing {expected - actual}, extra {actual - expected}")
    dynamic = check_dynamic(repositories)

    groups = check_sets("repository_sets", repositories)
    covered = set()
    revisions = 0
    for prefix in range(256):
        shard = f"{prefix:02X}"
        seen = defaultdict(set)
        for guid, group, properties in load("repository/entries/" + shard):
            check(guid[:2].upper() == shard, f"Wrong shard for {guid}")
            check("ID_" not in properties, f"Redundant ID for {guid}")
            ids = lookup(groups, group, "repository set")
            check(seen[guid].isdisjoint(ids), f"Duplicate revision for {guid}")
            seen[guid].update(ids)
            covered.update(ids)
            revisions += 1
    check(covered == set(range(len(repositories))), "REPO snapshot without entries")

    groups = check_sets("ores_sets", ores)
    images = load("repository/image_mappings")
    for path, key, group in images:
        check(path.startswith("images/") and re.fullmatch("[0-9A-F]{16}", key), path)
        lookup(groups, group, "ORES set")
    print(f"Verified {len(actual)} regular links, {dynamic} dynamic builds, "
          f"{revisions} entry revisions and {len(images)} image mappings.")


if __name__ == "__main__":
    main()
