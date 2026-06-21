import datetime
import json
import pathlib
import uuid
from typing import Literal

from wordle.game import WordleGame, MAX_ATTEMPTS
from wordle.words import load_words

Status = Literal["correct", "present", "absent"]

Feedback = list[tuple[str, Status]]

LOG_DIR = pathlib.Path(__file__).resolve().parent.parent / "saved-log"


class GameState:
    def __init__(self, game: WordleGame, round_num: int, total_rounds: int) -> None:
        self.round = round_num
        self.total_rounds = total_rounds
        self.guesses: list[Feedback] = list(game.guesses())
        self.remaining_attempts = game.remaining_attempts
        self.won = game.is_won()
        self.lost = game.is_lost()
        self.over = game.is_over()
        self.answer: str | None = game.answer() if game.is_over() else None

    def to_dict(self) -> dict:
        d: dict = {
            "round": self.round,
            "total_rounds": self.total_rounds,
            "guesses": [
                [{"letter": l, "status": s} for l, s in fb] for fb in self.guesses
            ],
            "remaining_attempts": self.remaining_attempts,
            "won": self.won,
            "lost": self.lost,
            "over": self.over,
        }
        if self.answer is not None:
            d["answer"] = self.answer
        return d


class WordleSession:
    def __init__(
        self,
        log_dir: str | pathlib.Path | None = None,
        round_limit: int | None = None,
        answer_count: int = 200,
        words: list[str] | None = None,
    ) -> None:
        self._all_words = load_words() if words is None else words
        self._total = len(self._all_words)
        self._answer_count = min(answer_count, self._total)
        self._answer_pool = self._all_words[: self._answer_count]
        self._valid_word_set: set[str] = set(self._all_words)
        self._round_limit = round_limit
        self._current_index = 0
        self._game: WordleGame | None = None
        self._log: list[dict] = []
        self.score = 0
        self._session_id = uuid.uuid4().hex
        self._log_dir = pathlib.Path(log_dir) if log_dir else LOG_DIR
        self._log_dir.mkdir(parents=True, exist_ok=True)
        self._log_path: pathlib.Path | None = None

    @property
    def log_path(self) -> pathlib.Path | None:
        return self._log_path

    @property
    def is_done(self) -> bool:
        if self._round_limit is not None and self._current_index >= self._round_limit:
            return True
        return self._current_index >= self._answer_count

    @property
    def total_rounds(self) -> int:
        if self._round_limit is not None:
            return self._round_limit
        return self._answer_count

    @property
    def current_round(self) -> int:
        return self._current_index + 1

    def _write_log(self, record: dict) -> None:
        self._log.append(record)
        word = record["word"]
        now = datetime.datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H%M%S")
        filename = f"{word}-{date_str}_{time_str}.json"
        self._log_path = self._log_dir / filename
        with open(self._log_path, "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2)

    def start_round(self) -> GameState | None:
        if self.is_done:
            return None
        self._game = WordleGame(
            self._answer_pool[self._current_index], self._valid_word_set
        )
        return GameState(self._game, self.current_round, self.total_rounds)

    def submit_guess(self, word: str) -> tuple[Feedback, GameState]:
        if self._game is None:
            raise RuntimeError("No active round. Call start_round() first.")
        if self._game.is_over():
            raise RuntimeError("Round is already over.")

        word = word.lower()
        if len(word) != 5 or not word.isalpha():
            raise ValueError("Guess must be 5 alphabetic letters.")

        feedback = self._game.guess(word)
        state = GameState(self._game, self.current_round, self.total_rounds)

        if self._game.is_over():
            now = datetime.datetime.now()
            record = {
                "word": self._answer_pool[self._current_index],
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S"),
                "result": "win" if self._game.is_won() else "lose",
                "guesses": len(self._game.guesses()),
                "session_id": self._session_id,
            }
            self._write_log(record)
            if self._game.is_won():
                self.score += 1
            self._current_index += 1

        return feedback, state

    def get_state(self) -> GameState | None:
        if self._game is None:
            return None
        return GameState(self._game, self.current_round, self.total_rounds)


class LooseWordleSession(WordleSession):
    def start_round(self) -> GameState | None:
        if self.is_done:
            return None
        self._game = WordleGame(
            self._answer_pool[self._current_index], valid_words=None
        )
        return GameState(self._game, self.current_round, self.total_rounds)
