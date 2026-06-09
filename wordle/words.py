import pathlib


def _data_dir() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parent.parent / "data"


def words_path() -> pathlib.Path:
    return _data_dir() / "words.txt"


def load_words(path: str | pathlib.Path | None = None) -> list[str]:
    if path is None:
        path = words_path()
    words: list[str] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            word = line.strip().lower()
            if len(word) == 5 and word.isascii() and word.isalpha():
                words.append(word)
    return words


def load_answer_pool(
    path: str | pathlib.Path | None = None, count: int = 200
) -> list[str]:
    all_words = load_words(path)
    return all_words[:count]


def valid_word_set(path: str | pathlib.Path | None = None) -> set[str]:
    return set(load_words(path))
