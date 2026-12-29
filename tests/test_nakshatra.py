import pytest

from src.astrology.nakshatra import (
    calculate_nakshatra,
    NAKSHATRAS,
    PLANETARY_RULERS,
    NAKSHATRA_WIDTH,
    PADA_WIDTH,
)


@pytest.mark.parametrize("index", range(27))
def test_all_nakshatras(index):
    longitude = (index + 0.5) * NAKSHATRA_WIDTH

    result = calculate_nakshatra(longitude)

    assert result.name == NAKSHATRAS[index]
    assert result.index == index


@pytest.mark.parametrize("index", range(108))
def test_all_padas(index):
    longitude = (index + 0.5) * PADA_WIDTH

    result = calculate_nakshatra(longitude)

    assert result.index == index // 4
    assert result.pada == index % 4 + 1


@pytest.mark.parametrize("index", range(27))
def test_planetary_rulers(index):
    longitude = (index + 0.5) * NAKSHATRA_WIDTH

    result = calculate_nakshatra(longitude)

    assert result.ruler == PLANETARY_RULERS[index % 9]


@pytest.mark.parametrize(
    "longitude, expected_name, expected_pada",
    [
        (0, "Ashwini", 1),
        (15, "Bharani", 1),
        (45, "Rohini", 2),
        (230, "Jyeshtha", 2),
        (359, "Revati", 4),
        (360, "Ashwini", 1),
        (720, "Ashwini", 1),
        (-1, "Revati", 4),
    ]
)
def test_reference_positions(
    longitude, expected_name, expected_pada
):
    result = calculate_nakshatra(longitude)

    assert result.name == expected_name
    assert result.pada == expected_pada


@pytest.mark.parametrize("index", range(1, 27))
def test_nakshatra_boundaries(index):
    boundary = index * NAKSHATRA_WIDTH

    before = calculate_nakshatra(boundary - 1e-7)
    after = calculate_nakshatra(boundary + 1e-7)

    assert before.index == index - 1
    assert after.index == index


@pytest.mark.parametrize("index", range(1, 108))
def test_pada_boundaries(index):
    boundary = index * PADA_WIDTH

    before = calculate_nakshatra(boundary - 1e-7)
    after = calculate_nakshatra(boundary + 1e-7)

    before_index = before.index * 4 + before.pada - 1
    after_index = after.index * 4 + after.pada - 1

    assert before_index == index - 1
    assert after_index == index


def test_degree_in_nakshatra():
    result = calculate_nakshatra(45)

    assert result.degree_in_nakshatra == pytest.approx(5)


@pytest.mark.parametrize(
    "longitude",
    [float("nan"), float("inf"), float("-inf")]
)
def test_invalid_longitude(longitude):
    with pytest.raises(ValueError):
        calculate_nakshatra(longitude)
