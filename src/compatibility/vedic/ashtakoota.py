from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType


KOOTA_WEIGHTS = MappingProxyType({
    "Varna": 1,
    "Vashya": 2,
    "Tara": 3,
    "Yoni": 4,
    "Graha Maitri": 5,
    "Gana": 6,
    "Bhakoot": 7,
    "Nadi": 8,
})

MAXIMUM_SCORE = sum(KOOTA_WEIGHTS.values())


@dataclass(frozen=True)
class KootaScore:
    name: str
    score: float
    explanation: str = ""

    def __post_init__(self):
        if self.name not in KOOTA_WEIGHTS:
            raise ValueError("Unknown Koota category")

        if not isfinite(self.score):
            raise ValueError("Score must be finite")

        if not 0 <= self.score <= self.maximum:
            raise ValueError("Score exceeds permitted range")

    @property
    def maximum(self) -> int:
        return KOOTA_WEIGHTS[self.name]


@dataclass(frozen=True)
class AshtakootaResult:
    scores: tuple[KootaScore, ...]

    def __post_init__(self):
        names = [item.name for item in self.scores]

        if len(names) != len(set(names)):
            raise ValueError("Duplicate Koota categories")

        if set(names) != set(KOOTA_WEIGHTS):
            raise ValueError(
                "All eight Koota categories are required"
            )

    @property
    def total_score(self) -> float:
        return sum(item.score for item in self.scores)

    @property
    def maximum_score(self) -> int:
        return MAXIMUM_SCORE

    @property
    def percentage(self) -> float:
        return self.total_score / self.maximum_score * 100

    def to_dict(self) -> dict:
        return {
            "system": "Traditional Ashtakoota",
            "total_score": self.total_score,
            "maximum_score": self.maximum_score,
            "percentage": round(self.percentage, 2),
            "categories": {
                item.name: {
                    "score": item.score,
                    "maximum": item.maximum,
                    "explanation": item.explanation,
                }
                for item in self.scores
            },
            "disclaimer": (
                "Traditional astrological score, not a "
                "scientifically validated prediction "
                "of relationship success."
            ),
        }


def aggregate_koota_scores(
    scores: dict[str, float]
) -> AshtakootaResult:
    """Aggregate scores from all eight Koota categories."""

    return AshtakootaResult(
        scores=tuple(
            KootaScore(name=name, score=score)
            for name, score in scores.items()
        )
    )
