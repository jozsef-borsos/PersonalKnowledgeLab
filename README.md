# PersonalKnowledgeLab

[![PacktClip tests](https://github.com/jozsef-borsos/PersonalKnowledgeLab/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/jozsef-borsos/PersonalKnowledgeLab/actions/workflows/tests.yml)

Before buying another 23 technical books, I wanted to know what I already owned. That question led to PacktClip, a Python tool for collecting catalogue metadata from a personal Packt library.

## First milestone · 30 December 2026

I browsed the library manually on Windows and copied each page with Ctrl+A and Ctrl+C. PacktClip watched the clipboard, checked the record count and saved each accepted page as UTF-8 text. It made no network requests and needed no account credentials.

A separate offline analysis produced a searchable spreadsheet and a SQLite database. Each catalogue entry links back to every page and position where it appeared.

| Measure | Result |
| --- | ---: |
| Pages collected | 91 |
| Record occurrences | 2,169 |
| Distinct metadata blocks | 1,906 |
| Blocks seen once | 1,670 |
| Blocks seen twice | 209 |
| Blocks seen three times | 27 |

The totals reconcile in two ways. The first 90 pages held 24 records each and the last held 9. Counting repeated blocks gives the same result with 1,670 + 2 × 209 + 3 × 27 = 2,169.

Some titles and author lists were truncated. Without stable product identifiers, the number of distinct works remains unknown. Matching the expected count alone cannot rule out pagination errors.

## Two assumptions that failed

- **Page 17.** The first version rejected a whole page when one entry repeated. Version 1.1 preserved repeated entries and checked for an exact repeat of the ordered page records separately.
- **Page 73.** A video listed its duration as a bare `0`. The parser recognised only 23 of 24 records. Version 1.2 accepted the zero after the publication date and kept the original value for review.

## Collaboration and scope

I defined the requirements, chose the collection constraints, tested the tool on Windows and reported failures. ChatGPT generated the Python implementation, revised it using my test results and helped analyse the catalogue.

The repository contains the Windows collector, synthetic tests and a GitHub Actions workflow. The SQLite and spreadsheet exports came from a separate analysis. Personal library exports and account data stay private.

## Run the tests

From the repository root, use Python 3.9 or later. The tests use the standard library and temporary files.

```bash
python3 -m unittest discover -s tests -v
```

GitHub Actions runs this command on Ubuntu for pushes and pull requests. It exercises parsing, validation and file handling. I tested clipboard capture and sound notifications manually on Windows.

## Replay the two failures

From a full clone with all three local tags, run the following command in Bash on Linux or WSL.

```bash
bash tests/history.sh
```

The script uses Git to read each tagged version into a temporary directory. It runs the same eight tests against each version without switching branches. The script succeeds when the observed failures match the table.

| Test case | v1.0.0 | v1.1.0 | v1.2.0 |
| --- | --- | --- | --- |
| Save a full book page | Pass | Pass | Pass |
| Parse a video duration | Pass | Pass | Pass |
| Preserve duplicate entries | Fail | Pass | Pass |
| Recognise a bare zero as a record boundary | Fail | Fail | Pass |
| Reject a repeated page | Pass | Pass | Pass |
| Reject an incomplete page | Pass | Pass | Pass |
| Ignore unrelated clipboard text | Pass | Pass | Pass |
| Accept nine records on the final page | Pass | Pass | Pass |
| **Passed** | **6/8** | **7/8** | **8/8** |

## Using the collector

The [collector](src/packtclip/packtclip.py) assumes an English catalogue with 2,169 entries and 24 items per full page. Adjust `TOTAL` and `SIZE` for a different collection.

Copy the script to a private, writable folder on Windows. Run `python packtclip.py` there with Tkinter available. The script reads clipboard changes while running. Copy each catalogue page in order with Ctrl+A and Ctrl+C, and check the confirmation before moving on. Stop with Ctrl+C in the terminal before copying sensitive information.

The collector saves the full accepted text beside the script. It assigns filenames in capture order and resumes from existing files. Check the browser page number yourself to avoid skipping a page.

## Next steps

- Rebuild the catalogue from synthetic input and verify source references.
- Compare keyword search with semantic search on the same collection.
