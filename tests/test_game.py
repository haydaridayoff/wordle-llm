import pytest

from wordle.game import WordleGame


class TestGuess:
    def test_all_correct(self):
        game = WordleGame("crane")
        result = game.guess("crane")
        assert [(l, s) for l, s in result] == [
            ("c", "correct"),
            ("r", "correct"),
            ("a", "correct"),
            ("n", "correct"),
            ("e", "correct"),
        ]
        assert game.is_won()

    def test_mixed_feedback(self):
        game = WordleGame("brain")
        result = game.guess("crane")
        statuses = [s for _, s in result]
        assert statuses == ["absent", "correct", "correct", "present", "absent"]

    def test_duplicate_letters_both_correct(self):
        game = WordleGame("crane")
        result = game.guess("crane")
        assert [s for _, s in result] == [
            "correct",
            "correct",
            "correct",
            "correct",
            "correct",
        ]

    def test_guess_letter_shares_none(self):
        game = WordleGame("tiger")
        result = game.guess("candy")
        assert [s for _, s in result] == [
            "absent",
            "absent",
            "absent",
            "absent",
            "absent",
        ]

    def test_any_five_letter_word_accepted(self):
        game = WordleGame("crane")
        result = game.guess("apple")
        statuses = [s for _, s in result]
        assert statuses == ["present", "absent", "absent", "absent", "correct"]


class TestWinLoss:
    def test_won_on_first_guess(self):
        game = WordleGame("crane")
        game.guess("crane")
        assert game.is_won()
        assert not game.is_lost()
        assert game.is_over()

    def test_lost_after_six_wrong(self):
        game = WordleGame("crane")
        guesses = ["slime", "brain", "tiger", "piano", "grape", "lemon"]
        for g in guesses:
            game.guess(g)
        assert game.is_lost()
        assert not game.is_won()
        assert game.is_over()

    def test_not_over_during_game(self):
        game = WordleGame("crane")
        game.guess("slime")
        assert not game.is_won()
        assert not game.is_lost()
        assert not game.is_over()

    def test_remaining_attempts_decreases(self):
        game = WordleGame("crane")
        assert game.remaining_attempts == 6
        game.guess("slime")
        assert game.remaining_attempts == 5

    def test_cannot_guess_after_game_over(self):
        game = WordleGame("crane")
        guesses = ["slime", "brain", "tiger", "piano", "grape", "lemon"]
        for g in guesses:
            game.guess(g)
        assert game.is_lost()
        assert game.remaining_attempts == 0


class TestInvalidGuesses:
    def test_wrong_length_raises(self):
        game = WordleGame("crane")
        with pytest.raises(ValueError, match="exactly 5 letters"):
            game.guess("cr")

    def test_non_alphabetic_raises(self):
        game = WordleGame("crane")
        with pytest.raises(ValueError, match="only letters"):
            game.guess("hel12")


class TestGuessesProperty:
    def test_guesses_returns_copies(self):
        game = WordleGame("crane")
        game.guess("slime")
        g = game.guesses()
        g.append([])
        assert len(game.guesses()) == 1


class TestAnswer:
    def test_answer_property(self):
        game = WordleGame("crane")
        assert game.answer() == "crane"

    def test_answer_normalized(self):
        game = WordleGame("CRANE")
        assert game.answer() == "crane"
