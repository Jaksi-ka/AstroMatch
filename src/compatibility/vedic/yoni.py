from types import MappingProxyType

from src.astrology.nakshatra import NAKSHATRAS
from src.compatibility.vedic.tara import get_nakshatra_index
from src.compatibility.vedic.ashtakoota import KootaScore


YONI_GROUPS = MappingProxyType({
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
})


YONI_BY_NAKSHATRA = MappingProxyType({
    nakshatra: animal
    for animal, nakshatras in YONI_GROUPS.items()
    for nakshatra in nakshatras
})


YONI_CATEGORIES = tuple(YONI_GROUPS)


def get_yoni(nakshatra: str) -> str:
    """Return the traditional symbolic animal category."""

    index = get_nakshatra_index(nakshatra)
    canonical_name = NAKSHATRAS[index]

    return YONI_BY_NAKSHATRA[canonical_name]


def validate_yoni_matrix(
    matrix: tuple[tuple[float, ...], ...]
) -> None:
    """Validate a supplied symmetric Yoni scoring matrix."""

    size = len(YONI_CATEGORIES)

    if len(matrix) != size:
        raise ValueError("Matrix must contain 14 rows")

    if any(len(row) != size for row in matrix):
        raise ValueError("Matrix must contain 14 columns")

    for i in range(size):
        for j in range(size):
            score = matrix[i][j]

            if score not in {0, 1, 2, 3, 4}:
                raise ValueError("Invalid Yoni score")

            if score != matrix[j][i]:
                raise ValueError("Matrix must be symmetric")


def calculate_yoni(
    first_nakshatra: str,
    second_nakshatra: str,
    matrix: tuple[tuple[float, ...], ...]
) -> KootaScore:
    """Calculate Yoni using an explicitly supplied matrix."""

    validate_yoni_matrix(matrix)

    first_animal = get_yoni(first_nakshatra)
    second_animal = get_yoni(second_nakshatra)

    first_index = YONI_CATEGORIES.index(first_animal)
    second_index = YONI_CATEGORIES.index(second_animal)

    score = matrix[first_index][second_index]

    return KootaScore(
        name="Yoni",
        score=score,
        explanation=(
            f"Symbolic categories: "
            f"{first_animal} and {second_animal}. "
            f"Matrix-based Yoni score: {score}/4. "
            "Not a scientifically validated measure "
            "of relationship compatibility."
        )
    )
