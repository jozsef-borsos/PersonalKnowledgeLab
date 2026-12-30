# PersonalKnowledgeLab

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

This initial commit documents the experiment. The public project will include the collector, synthetic test cases and offline processing code. Personal library exports and account data stay private.

## Next steps

- Turn both failure cases into repeatable regression tests.
- Rebuild the catalogue from synthetic input and verify source references.
- Compare keyword search with semantic search on the same collection.
