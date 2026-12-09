# ADR 0018 — Property Tests With Hypothesis Only: No CrossHair, No Assert Contracts

**Status:** Accepted

## Context

A few functions have rules that hold for every input: the CLI query parsers, `merge_history`,
the unique-solved count in `core/stats.py`, and the PDF embed/extract round trip. Example-based
tests check a handful of inputs. They missed an empty username before the colon in a positional
query, and C1 control characters lost in the PDF round trip.

Most of the code base is out of reach for any input-generating tool: crawlers do network I/O and
parse judge HTML through C and Rust extensions (aiohttp, selectolax, pydantic).

## Options Considered

### Option A: CrossHair, with leading `assert`s as preconditions

CrossHair runs functions on symbolic values and treats the leading `assert`s of a function as
preconditions it may assume.

**Rejected because:** it cannot see inside I/O, async code or C/Rust extensions, which is most of
this code. The pure functions it could reach are few and short, and Hypothesis covers them. Its
Hypothesis backend is still advisory in CrossHair's own CI, and CrossHair tends to support a new
CPython release later than other tools, while the Docker image already runs 3.15.

### Option B: In-function `assert`s that every property test then exercises

**Rejected because:** the inputs of these functions come from outside — CLI arguments,
`POST /api/merge` bodies, uploaded PDFs. `.claude/rules/python.md` keeps asserts for what the code
guarantees itself, because `python -O` strips them. A leading assert would also tell CrossHair to
assume away exactly the bad inputs worth testing.

### Option C: Hypothesis property tests (chosen)

`@given` tests next to the example tests, for pure functions whose rule can be stated for every
input.

## Decision

**Option C.** Input checks stay `raise ValueError`. A property test states the rule from outside
the function.

## Consequences

- `hypothesis` is a dev dependency. Its `ci` profile turns on by itself when `CI` is set, so CI
  runs are repeatable without a conftest.
- CrossHair can still be tried later as the `hypothesis-crosshair` backend on the same tests,
  behind an opt-in profile and outside `full-check`.
