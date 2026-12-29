from itertools import product

import pytest

from src.astrology.nakshatra import NAKSHATRAS

from src.compatibility.vedic.yoni import (
    YONI_GROUPS,
    YONI_CATEGORIES,
    YONI_BY_NAKSHATRA,
    get_yoni,
    validate_yoni_matrix,
    calculate_yoni,
)


EXPECTED_GROUPS = {
    "Horse": ("Ashwini", "Shatabhisha"),
    "Elephant": ("Bharani", "Revati"),
    "Sheep": ("Krittika", "Pushya"),
    "Serpent": ("Rohini", "Mrigashira"),
    "Dog": ("Ardra", "Mula"),
    "Cat": ("Punarvasu", "Ashlesha"),
    "Rat": ("Magha", "Purva Phalguni"),
    "Cow": ("Uttara Phalguni", "Uttara Bhadrapada"),
    "Buffalo": ("Hasta", "Swati"),
    "Tiger": ("Chitra", "Vishakha"),
    "Deer": ("Anuradha", "Jyeshtha"),
    "Monkey": ("Purva Ashadha", "Shravana"),
    "Mongoose": ("Uttara Ashadha",),
    "Lion": ("Dhanishta", "Purva Bhadrapada"),
}


EXPECTED_MAPPING = {
    nakshatra: animal
    for animal, names in EXPECTED_GROUPS.items()
    for nakshatra in names
}


CATEGORY_PAIRS = list(
    product(EXPECTED_GROUPS, repeat=2)
)


@pytest.fixture
def demo_matrix():
    return tuple(
        tuple(
            4 if i == j else (i + j) % 4
            for j in range(14)
        )
        for i in range(14)
    )


def test_category_count():
    assert len(YONI_CATEGORIES) == 14


def test_nakshatra_count():
    assert len(YONI_BY_NAKSHATRA) == 27


def test_complete_nakshatra_coverage():
    assert set(YONI_BY_NAKSHATRA) == set(NAKSHATRAS)


def test_no_duplicate_nakshatras():
    names = [
        name
        for group in YONI_GROUPS.values()
        for name in group
    ]

    assert len(names) == len(set(names)) == 27


@pytest.mark.parametrize(
    "nakshatra, animal",
    list(EXPECTED_MAPPING.items())
)
def test_yoni_mapping(nakshatra, animal):
    assert get_yoni(nakshatra) == animal


@pytest.mark.parametrize(
    "first, second",
    CATEGORY_PAIRS
)
def test_all_category_combinations(
    first, second, demo_matrix
):
    first_star = EXPECTED_GROUPS[first][0]
    second_star = EXPECTED_GROUPS[second][0]

    i = YONI_CATEGORIES.index(first)
    j = YONI_CATEGORIES.index(second)

    result = calculate_yoni(
        first_star,
        second_star,
        demo_matrix
    )

    assert result.name == "Yoni"
    assert result.maximum == 4
    assert result.score == demo_matrix[i][j]

    reverse = calculate_yoni(
        second_star,
        first_star,
        demo_matrix
    )

    assert result.score == reverse.score


@pytest.mark.parametrize(
    "animal",
    list(EXPECTED_GROUPS)
)
def test_same_category_score(animal, demo_matrix):
    nakshatra = EXPECTED_GROUPS[animal][0]

    result = calculate_yoni(
        nakshatra,
        nakshatra,
        demo_matrix
    )

    assert result.score == 4


@pytest.mark.parametrize(
    "name",
    ["ashwini", "ASHWINI", " Ashwini ", "aShWiNi"]
)
def test_input_normalization(name):
    assert get_yoni(name) == "Horse"


@pytest.mark.parametrize(
    "invalid",
    ["", "Unknown", None, 123, []]
)
def test_invalid_nakshatra(invalid):
    with pytest.raises(ValueError):
        get_yoni(invalid)


def test_valid_matrix(demo_matrix):
    assert validate_yoni_matrix(demo_matrix) is None


def test_invalid_row_count(demo_matrix):
    with pytest.raises(ValueError):
        validate_yoni_matrix(demo_matrix[:-1])


def test_invalid_column_count(demo_matrix):
    matrix = tuple(row[:-1] for row in demo_matrix)

    with pytest.raises(ValueError):
        validate_yoni_matrix(matrix)


@pytest.mark.parametrize(
    "invalid_score",
    [-1, 5, 2.5, float("nan"), float("inf")]
)
def test_invalid_matrix_scores(
    demo_matrix, invalid_score
):
    matrix = [list(row) for row in demo_matrix]
    matrix[0][0] = invalid_score

    with pytest.raises(ValueError):
        validate_yoni_matrix(matrix)


def test_asymmetric_matrix(demo_matrix):
    matrix = [list(row) for row in demo_matrix]
    matrix[0][1] = 4
    matrix[1][0] = 0

    with pytest.raises(ValueError):
        validate_yoni_matrix(matrix)


def test_immutable_mapping():
    with pytest.raises(TypeError):
        YONI_BY_NAKSHATRA["Ashwini"] = "Unknown"


def test_explanation(demo_matrix):
    result = calculate_yoni(
        "Ashwini",
        "Bharani",
        demo_matrix
    )

    assert "Horse" in result.explanation
    assert "Elephant" in result.explanation


def test_research_disclaimer(demo_matrix):
    result = calculate_yoni(
        "Ashwini",
        "Bharani",
        demo_matrix
    )

    assert "Not a scientifically validated" in (
        result.explanation
    )
