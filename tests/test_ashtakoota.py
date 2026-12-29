import pytest

from src.compatibility.vedic.ashtakoota import (
    KOOTA_WEIGHTS,
    MAXIMUM_SCORE,
    KootaScore,
    AshtakootaResult,
    aggregate_koota_scores,
)


@pytest.fixture
def valid_scores():
    return {
        "Varna": 1,
        "Vashya": 2,
        "Tara": 3,
        "Yoni": 3,
        "Graha Maitri": 4,
        "Gana": 5,
        "Bhakoot": 7,
        "Nadi": 8,
    }


def test_category_count():
    assert len(KOOTA_WEIGHTS) == 8


def test_maximum_score():
    assert MAXIMUM_SCORE == 36


def test_total_score(valid_scores):
    result = aggregate_koota_scores(valid_scores)
    assert result.total_score == 33


def test_percentage(valid_scores):
    result = aggregate_koota_scores(valid_scores)
    assert result.percentage == pytest.approx(
        91.6666666667
    )


def test_perfect_score():
    result = aggregate_koota_scores(
        dict(KOOTA_WEIGHTS)
    )

    assert result.total_score == 36
    assert result.percentage == 100


def test_zero_score():
    scores = {
        name: 0 for name in KOOTA_WEIGHTS
    }

    result = aggregate_koota_scores(scores)

    assert result.total_score == 0
    assert result.percentage == 0


@pytest.mark.parametrize(
    "name, maximum",
    list(KOOTA_WEIGHTS.items())
)
def test_category_maximum(name, maximum):
    result = KootaScore(name, maximum)
    assert result.maximum == maximum


@pytest.mark.parametrize(
    "name, maximum",
    list(KOOTA_WEIGHTS.items())
)
def test_excessive_scores(name, maximum):
    with pytest.raises(ValueError):
        KootaScore(name, maximum + 1)


@pytest.mark.parametrize(
    "name",
    list(KOOTA_WEIGHTS)
)
def test_negative_scores(name):
    with pytest.raises(ValueError):
        KootaScore(name, -1)


@pytest.mark.parametrize(
    "score",
    [float("nan"), float("inf"), float("-inf")]
)
def test_non_finite_scores(score):
    with pytest.raises(ValueError):
        KootaScore("Varna", score)


def test_unknown_category():
    with pytest.raises(ValueError):
        KootaScore("Unknown", 1)


def test_missing_category(valid_scores):
    del valid_scores["Nadi"]

    with pytest.raises(ValueError):
        aggregate_koota_scores(valid_scores)


def test_duplicate_category(valid_scores):
    scores = tuple(
        KootaScore(name, score)
        for name, score in valid_scores.items()
    )

    with pytest.raises(ValueError):
        AshtakootaResult(
            scores + (KootaScore("Varna", 1),)
        )


def test_empty_scores():
    with pytest.raises(ValueError):
        aggregate_koota_scores({})


def test_fractional_score():
    result = KootaScore("Vashya", 1.5)
    assert result.score == 1.5


def test_serialization(valid_scores):
    result = aggregate_koota_scores(valid_scores)
    data = result.to_dict()

    assert data["total_score"] == 33
    assert data["maximum_score"] == 36
    assert data["percentage"] == 91.67
    assert len(data["categories"]) == 8
    assert data["categories"]["Nadi"]["maximum"] == 8


def test_research_disclaimer(valid_scores):
    result = aggregate_koota_scores(valid_scores)

    assert "not a scientifically validated" in (
        result.to_dict()["disclaimer"]
    )


def test_immutable_weights():
    with pytest.raises(TypeError):
        KOOTA_WEIGHTS["Varna"] = 10
