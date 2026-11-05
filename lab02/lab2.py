from pathlib import Path
from typing import Iterator, Sequence


DATASET_NAME = "snehaanbhawal/netflix-tv-shows-and-movie-list"
DATASET_FILE = "netflix_list.csv"


def find_dataset() -> Path:
    """Повернути шлях до CSV або завантажити його з Kaggle."""
    local_file = Path(DATASET_FILE)
    if local_file.exists():
        return local_file

    try:
        import kagglehub
    except ImportError as error:
        raise FileNotFoundError(
            f"Не знайдено {DATASET_FILE}. Покладіть файл у поточну директорію "
            "або встановіть kagglehub для завантаження з Kaggle."
        ) from error

    downloaded_path = Path(kagglehub.dataset_download(DATASET_NAME))
    candidates = list(downloaded_path.rglob(DATASET_FILE))
    if not candidates:
        raise FileNotFoundError(
            f"У завантаженому датасеті не знайдено {DATASET_FILE}: "
            f"{downloaded_path}"
        )
    return candidates[0]


def read_dataset(path: Path) -> tuple[list[str], list[list[str]]]:
    """Зчитати CSV в список списків, розділяючи рядки методом split(',')."""
    with path.open("r", encoding="utf-8") as file:
        lines = [line.rstrip("\r\n") for line in file]

    if not lines:
        raise ValueError(f"Файл {path} порожній.")

    header = [column.strip() for column in lines[0].split(",")]
    rows = [
        [value.strip() for value in line.split(",")]
        for line in lines[1:]
        if line.strip()
    ]
    return header, rows


def column_indexes(header: Sequence[str]) -> dict[str, int]:
    """Створити індекси колонок і перевірити наявність потрібних полів."""
    indexes = {name.strip().lower(): number for number, name in enumerate(header)}
    required = {
        "rating": ("rating", "averagerating"),
        "language": ("language",),
        "type": ("type",),
        "end_year": ("endyear", "end_year"),
        "cast": ("cast",),
        "is_adult": ("isadult", "is_adult"),
        "num_votes": ("numvotes", "num_votes"),
        "title": ("title", "primarytitle"),
        "episodes": ("episodes", "numepisodes", "numberofepisodes"),
    }
    result: dict[str, int] = {}
    missing: list[str] = []
    for target, aliases in required.items():
        match = next((indexes[alias] for alias in aliases if alias in indexes), None)
        if match is None:
            missing.append("/".join(aliases))
        else:
            result[target] = match
    if missing:
        raise ValueError(f"У заголовку відсутні колонки: {', '.join(missing)}")
    return result


def value(row: Sequence[str], index: int) -> str:
    return row[index].strip() if index < len(row) else ""


def as_float(text: str) -> float | None:
    try:
        return float(text)
    except ValueError:
        return None


def as_int(text: str) -> int | None:
    try:
        return int(float(text))
    except ValueError:
        return None


def high_rated_first_five(
    rows: Sequence[Sequence[str]], indexes: dict[str, int]
) -> list[list[str]]:
    """Повернути перші п'ять колонок записів із рейтингом понад 7.5."""
    return [
        list(row[:5])
        for row in rows
        if (rating := as_float(value(row, indexes["rating"]))) is not None
        and rating > 7.5
    ]


def english_finished_after_2015(
    rows: Sequence[Sequence[str]], indexes: dict[str, int]
) -> Iterator[Sequence[str]]:
    """Поступово повертати англомовні фільми або серіали після 2015 року."""
    for row in rows:
        language = value(row, indexes["language"]).lower()
        item_type = value(row, indexes["type"]).lower()
        end_year = as_int(value(row, indexes["end_year"]))
        is_movie_or_series = "movie" in item_type or "series" in item_type
        if language == "english" and is_movie_or_series and end_year is not None and end_year > 2015:
            yield row


class CastIterator:
    """Ітератор, який повертає cast довжиною понад 50 символів."""

    def __init__(self, rows: Sequence[Sequence[str]], cast_index: int) -> None:
        self._rows = rows
        self._cast_index = cast_index
        self._position = 0

    def __iter__(self) -> "CastIterator":
        return self

    def __next__(self) -> str:
        while self._position < len(self._rows):
            row = self._rows[self._position]
            self._position += 1
            cast = value(row, self._cast_index)
            if len(cast) > 50:
                return cast
        raise StopIteration


def adult_count_and_average_rating(
    rows: Sequence[Sequence[str]], indexes: dict[str, int]
) -> tuple[int, float]:
    """Порахувати дорослі записи та середній рейтинг при numVotes > 1000."""
    adult_count = sum(
        value(row, indexes["is_adult"]) == "1" for row in rows
    )
    ratings = [
        rating
        for row in rows
        if (votes := as_int(value(row, indexes["num_votes"]))) is not None
        and votes > 1000
        and (rating := as_float(value(row, indexes["rating"]))) is not None
    ]
    return adult_count, (sum(ratings) / len(ratings) if ratings else 0.0)


def titles_with_many_episodes_and_above_average(
    rows: Sequence[Sequence[str]], indexes: dict[str, int]
) -> list[str]:
    """Повернути назви з понад 10 епізодами та рейтингом вище середнього."""
    valid_ratings = (
        rating
        for row in rows
        if (rating := as_float(value(row, indexes["rating"]))) is not None
    )
    ratings = list(valid_ratings)
    average = sum(ratings) / len(ratings) if ratings else 0.0
    return [
        value(row, indexes["title"])
        for row in rows
        if (episodes := as_int(value(row, indexes["episodes"]))) is not None
        and episodes > 10
        and (rating := as_float(value(row, indexes["rating"]))) is not None
        and rating > average
    ]


def main() -> None:
    dataset_path = find_dataset()
    header, rows = read_dataset(dataset_path)
    indexes = column_indexes(header)

    high_rated = high_rated_first_five(rows, indexes)
    finished = list(english_finished_after_2015(rows, indexes))
    first_cast = []
    for cast in CastIterator(rows, indexes["cast"]):
        first_cast.append(cast)
        if len(first_cast) == 10:
            break
    adult_count, average_rating = adult_count_and_average_rating(rows, indexes)
    selected_titles = titles_with_many_episodes_and_above_average(rows, indexes)

    print(f"Файл: {dataset_path}")
    print(f"Записів із рейтингом > 7.5 (перші 5 колонок): {len(high_rated)}")
    print(f"Англомовних фільмів/серіалів після 2015 року: {len(finished)}")
    print("Перші 10 записів cast довжиною понад 50 символів:")
    for number, cast in enumerate(first_cast, start=1):
        print(f"{number}. {cast}")
    print(f"Дорослих шоу/фільмів: {adult_count}")
    print(f"Середній рейтинг при numVotes > 1000: {average_rating:.2f}")
    print("Назви з понад 10 епізодами та рейтингом вище середнього:")
    for title in selected_titles:
        print(title)


if __name__ == "__main__":
    main()
