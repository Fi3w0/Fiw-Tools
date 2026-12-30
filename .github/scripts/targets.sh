# shellcheck shell=bash disable=SC2034
# Everything the release scripts and workflows need to know about this mod. Sourced, never run.
# The scripts and workflows themselves are identical in every Fiw mod repository.

# true also publishes to Modrinth (needs the MODRINTH_TOKEN secret). GitHub and CurseForge do not
# depend on it.
PUBLISH_MODRINTH="false"
# Modrinth project id or slug. Modrinth publishing refuses to run while this is empty.
MODRINTH_PROJECT="VHLQczbA"
# CurseForge project id (a number). CurseForge is skipped while this is empty.
CURSEFORGE_PROJECT="1882111"
# Where the mod runs, as CurseForge tags: "Server", "Client" or "Client Server".
CURSEFORGE_ENVIRONMENT="Server"
# release, beta or alpha. Anything but release is also a GitHub pre-release.
RELEASE_TYPE="release"
# Name used in release and version titles.
DISPLAY_NAME="Fiw Custom Items"
# gradle.properties key that holds the mod version (the single version source).
VERSION_KEY="mod_version"
# Kotlin on Modrinth: none, fabric-only (Fabric Language Kotlin on Fabric only) or external
# (also Kotlin for Forge on Forge/NeoForge). NeoForge jars bundle their own Kotlin runtime.
KOTLIN_RUNTIME="fabric-only"
# true declares LuckPerms as an optional Modrinth dependency.
OPTIONAL_LUCKPERMS="false"

# Headless client played against every production jar (see verify-target.sh).
PLAYER_SCRIPT=".github/player-tests/tools.cjs"
PLAYER_PHASES="first,restart"

# Minecraft versions the headless test client cannot join yet (space separated). Their targets
# run the boot and console checks only (verify-target.sh). mineflayer 4.39 stops at 26.1.
NO_CLIENT_MINECRAFT="26.3"
# Console-only checks for those versions: loads the QA pack and checks every item and recipe builds.
NO_CLIENT_SCRIPT=".github/player-tests/tools-console.cjs"

# Every released jar, newest Minecraft first: "<module> <modrinth loader> <minecraft version>".
TARGETS=(
  "fabric-26.3 fabric 26.3"
  "neoforge-26.3 neoforge 26.3"
  "fabric-26.1.2 fabric 26.1.2"
  "neoforge-26.1.2 neoforge 26.1.2"
  "fabric-1.21.11 fabric 1.21.11"
  "neoforge-1.21.11 neoforge 1.21.11"
  "fabric-1.21.8 fabric 1.21.8"
  "neoforge-1.21.8 neoforge 1.21.8"
  "fabric-1.21.1 fabric 1.21.1"
  "neoforge-1.21.1 neoforge 1.21.1"
)

# Path of the built jar of <module> for mod version <version>.
jar_path() {
  echo "$1/build/libs/fiw-tools-$1-$2.jar"
}
