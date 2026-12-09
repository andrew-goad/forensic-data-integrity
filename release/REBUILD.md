# Rebuild the offline kit and website

These instructions prepare a future reviewed edition. The published teaching kit and historical v1.0.0 attachments remain frozen. Documentation and collector changes on main do not rebuild or requalify those downloads, and changed main is not a byte-exact reproduction recipe for an already published kit.

Run from the repository root with Python 3.12. The release builder uses only the standard library. Choose a fresh destination. The build stops if it already exists.

```powershell
py -3.12 release/build_release.py --output build
Get-FileHash -Algorithm SHA256 build/downloads/Forensic_Scorecard_Kit.zip
```

On macOS and Linux, use `python3 release/build_release.py --output build` and `shasum -a 256 build/downloads/Forensic_Scorecard_Kit.zip` or `sha256sum`. Compare the digest with `build/downloads/SHA256SUMS.txt`.

| Output | Intended use |
| --- | --- |
| `build/downloads/Forensic_Scorecard_Kit.zip` | Release attachment. Extract to a new folder and open `START_HERE.md` or `site/index.html`. |
| `build/downloads/SHA256SUMS.txt` | Release attachment identifying the whole ZIP. The ZIP also lists hashes of its own files. |
| `build/pages/` | GitHub Pages deployment. Includes the same operator ZIP and checksum file under `downloads/`. |

The builder checks ZIP membership, paths selected from the source, file contents, the inner checksum manifest and both website download copies. ZIP timestamps, member order, permissions and compression settings are fixed. Compare compressed byte identities using the same Python and zlib versions; the inner manifest identifies the extracted bytes independently. In the extracted kit, the button for the Python kit opens the bundled run guide. The published website button downloads the ZIP.

The F1 private teaching revision includes the owned `release/` build scripts and `PUBLIC_DISCLOSURE_POLICY.md` in addition to the engine, examples, tests and run procedures. This makes the new kit's rebuild path inspectable. It creates a new teaching-kit identity; it does not change the original v1.0.0 release attachments. Full working conversations remain excluded, while the repository's selected attributed AI-collaboration account remains available.

The F1 negative-control receipt is produced by `python -B release/prepare_negative_control.py --write` (Python and Node required). Omitting `--write` executes both checks and compares the result to the retained receipt. This verifies a deliberately bad in-memory copy without running the lending simulation or Python reporting engine. `prepare_collection.py` also checks the receipt's source hashes before exposing it with the local evidence page.

For a new versioned release, use the owner-approved commit and its release description in `RELEASE_NOTES.md`. Attach only the two files in `build/downloads/` after that new edition is reviewed. Any Pages deployment needs an exact publication contract matching the newly built bytes. Do not dispatch changed main against a previously bound artifact manifest. The existing workflow remains manual; this documentation correction does not deploy the site. Verify the public release files and the Pages download by SHA-256. The private owner handoff and chat export materials are outside the public release.

The historical dashboard graphic is retained in repository history and the source checkout. The operator kit includes the measured CDS workbook and presentation as its worked outputs.

The release build checks the seven published case records before packaging. After an intentional study update, rerun the case using its input, declared field rules and local reproduction procedure. Run `python release/prepare_collection.py --write` to refresh the saved reports, site downloads and evidence pages, then `python -B validation/verify_collection.py --root .` for the cross-engine check. A change to a calculation or a reader-facing interpretation requires its supporting evidence to be reviewed as well.

Project names on the hosted portfolio scorecards and their evidence pages open the corresponding live exhibit. The GitHub README and portfolio guide link to those exhibits as well. The builder adapts those navigation links separately for the new hosted and offline copies. The historical v1.0.0 attachment remains a separate unchanged artifact; the F1 teaching revision has its own checksum.

The builder also supplies `pages/downloads/Forensic_Scorecard_Teaching_Kit.zip` and its matching `Forensic_Teaching_Kit_SHA256.txt`. A future teaching edition requires its own reviewed source, runtime, member inventory, final ZIP identity and publication contract. Use the immutable v1.0.0 tag and the recorded runtime for historical reproduction. Its two existing GitHub attachments retain their published hashes.

## Whole-archive checksums and release-copy inputs

The frozen teaching ZIP already contains a manifest-covered copy of `release/v1.0.0-public-page.md`. The previous statement that this description was outside that archive and checksum-neutral was incorrect. Updating a whole-ZIP digest inside that member changes the member manifest and the enclosing ZIP. Keep the existing archive unchanged and use its external named checksum for its identity.

For future builds, the collector excludes `release/v1.0.0-public-page.md` from archive inputs. The live GitHub release body and this mutable source copy can then record the final whole-archive identity without changing that archive. Other release documentation, including this rebuild guide, remains an input; README and source changes can also change a future kit's identity.

Assemble the intended member bytes and their inner `KIT_SHA256SUMS.txt` first, then seal the ZIP. The inner manifest lists the delivered members and excludes itself. Measure the final ZIP's byte count and SHA-256, write the external named checksum files, and only then update the [release description](v1.0.0-public-page.md) and GitHub Releases from those measured values. Verify the complete member set, inner hashes, final ZIP, external checksums and every advertised download copy. Do not put the final enclosing-ZIP digest into one of its own member files.

This input-model correction does not create a new kit or extend historical runtime or independent-audit acceptance. The current teaching and historical v1.0.0 archives, tags and attached checksum files remain unchanged.
