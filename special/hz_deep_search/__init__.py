"""HZ Deep Search (experimental mode HZ_DEEP_SEARCH): research area separate from the production search.

Reads production data read-only and writes only to dashboard/data/hz-deep-search/. Never changes scores,
ranks, status fields or the database of the production pipeline. Concept: HZ_DEEP_SEARCH_CONCEPT.md.
"""
MODE = "HZ_DEEP_SEARCH"
