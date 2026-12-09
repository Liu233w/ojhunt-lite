"""Unit tests for core/stats.py — collect_solved_problems() and get_unique_solved()."""

from types import SimpleNamespace

from hypothesis import given
from hypothesis import strategies as st

from ojhunt.core.stats import collect_solved_problems, get_unique_solved


def _result(*, success, solved_list, name="oj", is_aggregator=False, solved=0):
    return SimpleNamespace(
        success=success,
        solved_list=solved_list,
        solved=solved,
        crawler=SimpleNamespace(
            name=name,
            meta=SimpleNamespace(is_aggregator=is_aggregator),
        ),
    )


def test_empty_input():
    assert collect_solved_problems([]) == set()


def test_non_aggregator_prefixes_problems():
    r = _result(success=True, solved_list=["1000", "1001"], name="hdu")
    assert collect_solved_problems([r]) == {"hdu-1000", "hdu-1001"}


def test_aggregator_uses_labels_as_is():
    r = _result(
        success=True, solved_list=["codeforces-1A", "hdu-1000"], is_aggregator=True
    )
    assert collect_solved_problems([r]) == {"codeforces-1A", "hdu-1000"}


def test_failed_result_skipped():
    r = _result(success=False, solved_list=["1000"], name="hdu")
    assert collect_solved_problems([r]) == set()


def test_none_solved_list_skipped():
    r = _result(success=True, solved_list=None, name="hdu")
    assert collect_solved_problems([r]) == set()


def test_deduplication_across_aggregator_and_non_aggregator():
    # vjudge (aggregator) labels its problems as "hdu-1000"
    # hdu (non-aggregator) prefixes its own "1000" as "hdu-1000"
    # The two should collapse into one entry
    agg = _result(success=True, solved_list=["hdu-1000"], is_aggregator=True)
    non_agg = _result(success=True, solved_list=["1000"], name="hdu")
    assert collect_solved_problems([agg, non_agg]) == {"hdu-1000"}


def test_mix_success_and_failure():
    good = _result(success=True, solved_list=["1A"], name="cf")
    bad = _result(success=False, solved_list=["2B"], name="cf")
    assert collect_solved_problems([good, bad]) == {"cf-1A"}


def test_unique_solved_adds_listless_count():
    listed = _result(success=True, solved_list=["1A", "2B"], name="cf")
    listless = _result(success=True, solved_list=None, solved=50, name="luogu")
    assert get_unique_solved([listed, listless]) == 2 + 50


def test_unique_solved_skips_failed_listless():
    bad = _result(success=False, solved_list=None, solved=99, name="luogu")
    assert get_unique_solved([bad]) == 0


def test_unique_solved_dedupes_listed_but_adds_listless_raw():
    agg = _result(success=True, solved_list=["hdu-1000"], is_aggregator=True)
    hdu = _result(success=True, solved_list=["1000"], name="hdu")
    luogu = _result(success=True, solved_list=None, solved=10, name="luogu")
    assert get_unique_solved([agg, hdu, luogu]) == 1 + 10


def test_unique_solved_empty():
    assert get_unique_solved([]) == 0


_RESULTS = st.lists(
    st.builds(
        _result,
        success=st.booleans(),
        solved_list=st.none()
        | st.lists(st.sampled_from(["1000", "1A", "hdu-1000", "cf-1A"])),
        name=st.sampled_from(["hdu", "cf"]),
        is_aggregator=st.booleans(),
        solved=st.integers(min_value=0, max_value=100),
    ),
    max_size=6,
)


@given(_RESULTS, st.randoms())
def test_result_order_does_not_matter(results, random):
    shuffled = random.sample(results, len(results))
    assert collect_solved_problems(shuffled) == collect_solved_problems(results)
    assert get_unique_solved(shuffled) == get_unique_solved(results)


@given(_RESULTS, _RESULTS)
def test_more_results_never_lower_the_count(results, extra):
    combined = results + extra
    assert collect_solved_problems(results) <= collect_solved_problems(combined)
    assert get_unique_solved(results) <= get_unique_solved(combined)


@given(_RESULTS, _RESULTS)
def test_failed_results_change_nothing(results, others):
    failed = [SimpleNamespace(**vars(r) | {"success": False}) for r in others]
    assert get_unique_solved(results + failed) == get_unique_solved(results)


@given(_RESULTS)
def test_repeated_listed_results_count_once(results):
    listed = [r for r in results if r.solved_list]
    assert collect_solved_problems(results + listed) == collect_solved_problems(results)
