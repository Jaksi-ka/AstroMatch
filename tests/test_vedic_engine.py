import json
from itertools import product

import pytest

from src.compatibility.vedic.engine import (
    VedicMoonProfile,
    extract_moon_profile,
    calculate_ashtakoota,
)

from src.compatibility.vedic.ashtakoota import (
    AshtakootaResult,
    KOOTA_WEIGHTS,
)

from src.compatibility.vedic.yoni import (
    YONI_CATEGORIES,
)


@pytest.fixture
def demo_matrix():
    size = len(YONI_CATEGORIES)

    return tuple(
        tuple(
            4 if i == j else 2
            for j in range(size)
        )
        for i in range(size)
    )


@pytest.mark.parametrize(
    "longitude, sign, nakshatra",
    [
        (0, "Aries", "Ashwini"),
        (5, "Aries", "Ashwini"),
        (15, "Aries", "Bharani"),
        (30, "Taurus", "Krittika"),
        (45, "Taurus", "Rohini"),
        (60, "Gemini", "Mrigashira"),
        (90, "Cancer", "Punarvasu"),
        (120, "Leo", "Magha"),
        (180, "Libra", "Chitra"),
        (240, "Sagittarius", "Mula"),
        (300, "Aquarius", "Dhanishta"),
        (359, "Pisces", "Revati"),
    ]
)
def test_moon_profile_extraction(
    longitude, sign, nakshatra
):
    profile = extract_moon_profile(longitude)

    assert isinstance(profile, VedicMoonProfile)
    assert profile.moon_sign == sign
    assert profile.nakshatra == nakshatra
    assert 1 <= profile.pada <= 4


@pytest.mark.parametrize(
    "longitude, expected",
    [
        (360, 0),
        (720, 0),
        (-30, 330),
        (365, 5),
        (-1, 359),
    ]
)
def test_longitude_normalization(
    longitude, expected
):
    profile = extract_moon_profile(longitude)

    assert profile.moon_longitude == expected


def test_integrated_result_type(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    assert isinstance(result, AshtakootaResult)


def test_all_eight_categories(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    assert len(result.scores) == 8

    assert {
        item.name for item in result.scores
    } == set(KOOTA_WEIGHTS)


def test_category_order(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    assert tuple(
        item.name for item in result.scores
    ) == tuple(KOOTA_WEIGHTS)


def test_maximum_score(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    assert result.maximum_score == 36


def test_score_aggregation(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    assert result.total_score == sum(
        item.score for item in result.scores
    )


def test_percentage_calculation(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    assert result.percentage == pytest.approx(
        result.total_score / 36 * 100
    )


def test_reference_example(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    expected = {
        "Varna": 1,
        "Vashya": 2,
        "Tara": 1.5,
        "Yoni": 2,
        "Graha Maitri": 3,
        "Gana": 6,
        "Bhakoot": 0,
        "Nadi": 8,
    }

    actual = {
        item.name: item.score
        for item in result.scores
    }

    assert actual == expected
    assert result.total_score == 23.5


@pytest.mark.parametrize(
    "first, second",
    list(product(range(0, 360, 30), repeat=2))
)
def test_all_zodiac_boundary_combinations(
    first, second, demo_matrix
):
    result = calculate_ashtakoota(
        first, second, demo_matrix
    )

    assert len(result.scores) == 8
    assert result.maximum_score == 36
    assert 0 <= result.total_score <= 36
    assert 0 <= result.percentage <= 100

    for item in result.scores:
        assert 0 <= item.score <= item.maximum
        assert item.explanation


@pytest.mark.parametrize(
    "invalid",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ]
)
def test_invalid_longitude(invalid):
    with pytest.raises(ValueError):
        extract_moon_profile(invalid)


def test_invalid_first_longitude(demo_matrix):
    with pytest.raises(ValueError):
        calculate_ashtakoota(
            float("nan"), 45, demo_matrix
        )


def test_invalid_second_longitude(demo_matrix):
    with pytest.raises(ValueError):
        calculate_ashtakoota(
            5, float("inf"), demo_matrix
        )


def test_invalid_yoni_matrix():
    with pytest.raises(ValueError):
        calculate_ashtakoota(
            5, 45, ((4,),)
        )


def test_json_serialization(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    serialized = json.dumps(result.to_dict())
    restored = json.loads(serialized)

    assert restored["maximum_score"] == 36
    assert restored["total_score"] == result.total_score
    assert len(restored["categories"]) == 8


def test_research_disclaimer(demo_matrix):
    result = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    report = result.to_dict()

    assert "not a scientifically validated" in (
        report["disclaimer"].lower()
    )


def test_repeatability(demo_matrix):
    first = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    second = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    assert first == second


def test_equivalent_longitudes(demo_matrix):
    first = calculate_ashtakoota(
        5, 45, demo_matrix
    )

    second = calculate_ashtakoota(
        365, 405, demo_matrix
    )

    assert first == second
