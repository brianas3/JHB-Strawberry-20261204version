# Dependencies of the app

| ID | What | Version | Why | Approved |
|---|---|---|---|---|
| D10 | Flutter SDK (stable), installed in `/workspace/users/genai01/tools/flutter` | 3.47.6 (2026-10-01; Dart 3.13.5). sha256 of the archive checked against Google's release index | One code base for the mobile web app now and Android/iOS later | User, 2026-10-25 ("pake flutter … buat end-to-end di folder app") |
| D10 | `http` | 1.6.0 | Calls to the RAG API | same |
| D10 | `image_picker` | 1.2.4 | Camera and gallery (web: file input with `capture`) | same |
| D10 | `shared_preferences` | 2.5.6 | County and the scan history kept on the device | same |
| D10 | `url_launcher` | 6.3.3 | "Open on UC IPM" source links; Share by email / WhatsApp | same |
| D10 | Font: Atkinson Hyperlegible (from github.com/google/fonts) | as of 2026-10-25 | Body text, legible outdoors; bundled so the app never fetches fonts at runtime | same; SIL Open Font License 1.1, license file in `assets/fonts/` |
| D11 | Font: Archivo, variable (width and weight axes; github.com/google/fonts `ofl/archivo`) | as of 2026-10-25 | Display text of the "field scanner" redesign | User, 2026-10-25 (approved the redesign that named it: "gua suka yang lu propose … lakukan"); SIL OFL 1.1, `assets/fonts/OFL-Archivo.txt` |
| D11 | Archivo as bundled since 2026-11-10: `assets/fonts/Archivo.ttf` = the file above cut to Latin-1 + punctuation + arrows (both axes and all layout features kept). 246 KB instead of 659 KB (110 KB instead of 254 KB gzipped). Original kept, not bundled: `assets/fonts/source/Archivo[wdth,wght].ttf` (sha256 0e094a7d…) | same font | Smaller first load (2026-11-10). Home, examples sheet and result screen are pixel-identical before/after (headless Chrome, 0 pixels differ). Pinning weight 800 as well would save 65 KB more but moved title edges by sub-pixels, so it was not used | Within D11 (same font; OFL 1.1 allows modified versions, no Reserved Font Name). Owner to confirm |
| — | Tool, not shipped and not needed for builds: `fonttools` (`pyftsubset Archivo.ttf --unicodes=U+0020-007E,U+00A0-00FF,U+2010-2027,U+2030-203A,U+20AC,U+2122,U+2190-2193,U+2212 --layout-features='*'`), run once in a throwaway venv (deleted) | 4.68.0 (2026-11-10) | Made the file above. Re-run it from the original if titles ever need other characters (they would fall back to Roboto) | Owner to confirm (overnight decision, logged in `EXECUTION_LOG.md`) |
| — | Removed 2026-10-25: Bricolage Grotesque, Courier Prime | | Not used after the redesign | |

`flutter_lints` (dev) and transitive packages come with `flutter create`; exact versions are in `pubspec.lock`.
Flutter analytics are turned off (`flutter config --no-analytics`, `dart --disable-analytics`).
