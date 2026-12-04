/// Offline booth demo (`scripts/build_replay.sh`: `--dart-define=REPLAY=true`). The replay build answers the sample
/// photos with their recorded /app-api/analyze responses (`replay/<slug>.json`, served next to the build) and makes
/// no API call; any other photo gets [replayOnlySamples]. Both are compile-time constants, so the normal build
/// drops this code.
library;

const replayMode = bool.fromEnvironment('REPLAY');

/// Where and when the answers were recorded, from replay_data/manifest.json (set by the build script).
const replayNote = String.fromEnvironment('REPLAY_NOTE');

/// Shown under the title "Offline demo: sample photos only" when a photo is not one of the samples.
const replayOnlySamples =
    'This offline copy of the app has no connection to the advisor, so it only shows the recorded answers for the '
    'example photos. Pick one under "Try an example".';
