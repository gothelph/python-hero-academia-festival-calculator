import argparse
from decimal import Decimal
from fractions import Fraction


def participant(text: str) -> tuple[str, int]:
    name, separator, raw = text.partition("=")
    if not separator or not name.strip():
        raise argparse.ArgumentTypeError("формат участника — имя=рейтинг")
    try:
        rating = int(raw)
    except ValueError as error:
        raise argparse.ArgumentTypeError("рейтинг должен быть целым числом") from error
    if not 1 <= rating <= 1000:
        raise argparse.ArgumentTypeError("рейтинг должен быть от 1 до 1000")
    return name.strip(), rating


def advance(left: dict[str, Fraction], right: dict[str, Fraction], ratings: dict[str, int]):
    winners = dict.fromkeys((*left, *right), Fraction(0))
    for first, reach_first in left.items():
        for second, reach_second in right.items():
            match = reach_first * reach_second
            first_wins = Fraction(ratings[first], ratings[first] + ratings[second])
            winners[first] += match * first_wins
            winners[second] += match * (1 - first_wins)
    return winners


def tournament(players: list[tuple[str, int]]) -> tuple[dict[str, Fraction], dict[str, Fraction]]:
    ratings = dict(players)
    groups = [{name: Fraction(1)} for name, _ in players]
    while len(groups) > 2:
        groups = [advance(groups[index], groups[index + 1], ratings)
                  for index in range(0, len(groups), 2)]
    left, right = groups
    return left | right, advance(left, right, ratings)


def percentage(value: Fraction) -> str:
    decimal = 100 * Decimal(value.numerator) / Decimal(value.denominator)
    return f"{decimal:.2f}".replace(".", ",") + "%"


def main() -> int:
    parser = argparse.ArgumentParser(description="Моя геройская академия — прогноз спортивного фестиваля.")
    parser.add_argument("players", nargs="+", type=participant, metavar="ИМЯ=РЕЙТИНГ")
    args = parser.parse_args()

    if len(args.players) not in (2, 4, 8, 16):
        parser.error("для турнирной сетки нужны 2, 4, 8 или 16 участников")
    if len({name.casefold() for name, _ in args.players}) != len(args.players):
        parser.error("имена участников должны быть разными")

    finalists, winners = tournament(args.players)
    print("Участник — шанс выйти в финал, шанс победить")
    for name in sorted(winners, key=lambda name: -winners[name]):
        print(f"{name} — {percentage(finalists[name])}, {percentage(winners[name])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
