# Rebuild the offline kit and website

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

For a new versioned release, use the owner-approved commit and its release description in `RELEASE_NOTES.md`. Attach only the two files in `build/downloads/`. Configure GitHub Pages to use GitHub Actions and dispatch the repository's **Publish the reviewed forensic scorecard** workflow from the approved revision. Verify the public release files and the Pages download by SHA-256. The private owner handoff and chat export materials are outside the public release.

The historical dashboard graphic is retained in repository history and the source checkout. The operator kit includes the measured CDS workbook and presentation as its worked outputs.

The release build checks the seven published case records before packaging. After an intentional study update, rerun the case using its input, declared field rules and local reproduction procedure. Run `python release/prepare_collection.py --write` to refresh the saved reports, site downloads and evidence pages, then `python -B validation/verify_collection.py --root .` for the cross-engine check. A change to a calculation or a reader-facing interpretation requires its supporting evidence to be reviewed as well.

Project names on the hosted portfolio scorecards and their evidence pages open the corresponding live exhibit. The GitHub README and portfolio guide link to those exhibits as well. These navigation links are added to the website and online reading guides so the v1.0.0 offline download retains its audited checksum.

The Pages build also supplies `pages/downloads/Forensic_Scorecard_Teaching_Kit.zip` and its matching `Forensic_Teaching_Kit_SHA256.txt`. Publish current teaching updates through the Pages workflow. Build the original v1.0.0 operator from its tag to reproduce that release. Its two existing GitHub attachments retain their published hashes.

The published [v1.0.0 release description](v1.0.0-public-page.md) links the audited attachment and the current teaching kit. When the teaching kit changes, verify its public ZIP against the named Pages checksum and update its digest in this description and on GitHub Releases. This description lives outside the ZIP so its checksum can be recorded without changing the archive.
