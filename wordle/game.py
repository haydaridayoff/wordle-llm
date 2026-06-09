from typing import Literal

Status = Literal["correct", "present", "absent"]

MAX_ATTEMPTS = 6


class WordleGame:
    def __init__(self, answer: str, valid_words: set[str] | None = None) -> None:
        self._answer = answer.lower()
        self._valid_words = valid_words
        self._guesses: list[list[tuple[str, Status]]] = []
        self._won = False

    @property
    def remaining_attempts(self) -> int:
        return MAX_ATTEMPTS - len(self._guesses)

    def guess(self, word: str) -> list[tuple[str, Status]]:
        word = word.lower()

        if self.is_over():
            raise RuntimeError("Round is already over")

        if len(word) != 5:
            raise ValueError("Guess must be exactly 5 letters")
        if not word.isalpha():
            raise ValueError("Guess must contain only letters")
        if self._valid_words is not None and word not in self._valid_words:
            raise ValueError("Guess is not in the valid word list")

        result: list[tuple[str, Status]] = [(c, "absent") for c in word]
        answer_chars = list(self._answer)

        for i, ch in enumerate(word):
            if ch == answer_chars[i]:
                result[i] = (ch, "correct")
                answer_chars[i] = None

        for i, ch in enumerate(word):
            if result[i][1] == "correct":
                continue
            if ch in answer_chars:
                result[i] = (ch, "present")
                idx = answer_chars.index(ch)
                answer_chars[idx] = None

        self._guesses.append(result)

        if word == self._answer:
            self._won = True

        return result

    def is_won(self) -> bool:
        return self._won

    def is_lost(self) -> bool:
        return not self._won and self.remaining_attempts <= 0

    def is_over(self) -> bool:
        return self.is_won() or self.is_lost()

    def guesses(self) -> list[list[tuple[str, Status]]]:
        return list(self._guesses)

    def answer(self) -> str:
        return self._answer
