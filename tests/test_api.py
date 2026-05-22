import pathlib

import pytest

from wordle.api import WordleSession, GameState


@pytest.fixture
def session(tmp_path: pathlib.Path) -> WordleSession:
    return WordleSession(log_dir=tmp_path)


class TestWordleSession:
    def test_start_round_returns_state(self, session: WordleSession):
        state = session.start_round()
        assert isinstance(state, GameState)
        assert state.round == 1
        assert state.total_rounds == 10
        assert not state.over

    def test_round_increments_after_completion(self, session: WordleSession):
        session.start_round()
        _, state = session.submit_guess("crane")
        assert state.won
        assert state.over

        state2 = session.start_round()
        assert state2.round == 2

    def test_submit_guess_returns_feedback_and_state(self, session: WordleSession):
        session.start_round()
        feedback, state = session.submit_guess("crane")
        assert len(feedback) == 5
        assert all(s == "correct" for _, s in feedback)

    def test_lose_advances_to_next_round(self, session: WordleSession):
        session.start_round()
        for _ in range(6):
            _, state = session.submit_guess("hello")
        assert state.lost
        assert state.over
        assert session.current_round == 2

    def test_score_tracks_wins(self, session: WordleSession):
        session.start_round()
        session.submit_guess("crane")
        assert session.score == 1

    def test_is_done_after_all_rounds(self, session: WordleSession):
        for _ in range(10):
            session.start_round()
            for _ in range(6):
                _, state = session.submit_guess("hello")
                if state.over:
                    break
        assert session.is_done

    def test_submit_without_start_raises(self, session: WordleSession):
        with pytest.raises(RuntimeError, match="No active round"):
            session.submit_guess("crane")

    def test_submit_after_round_over_raises(self, session: WordleSession):
        session.start_round()
        session.submit_guess("crane")
        with pytest.raises(RuntimeError, match="already over"):
            session.submit_guess("hello")

    def test_submit_invalid_word_raises(self, session: WordleSession):
        session.start_round()
        with pytest.raises(ValueError, match="5 alphabetic"):
            session.submit_guess("hel12")

    def test_get_state_returns_none_before_start(self, session: WordleSession):
        assert session.get_state() is None

    def test_get_state_during_round(self, session: WordleSession):
        session.start_round()
        session.submit_guess("hello")
        state = session.get_state()
        assert len(state.guesses) == 1
        assert not state.over

    def test_csv_log_written_on_win(self, tmp_path: pathlib.Path):
        s = WordleSession(log_dir=tmp_path)
        s.start_round()
        s.submit_guess("crane")
        csv_files = list(tmp_path.iterdir())
        assert len(csv_files) == 1
        content = csv_files[0].read_text()
        assert "crane" in content
        assert "win" in content

    def test_csv_log_written_on_lose(self, tmp_path: pathlib.Path):
        s = WordleSession(log_dir=tmp_path)
        s.start_round()
        for _ in range(6):
            s.submit_guess("hello")
        csv_files = list(tmp_path.iterdir())
        assert len(csv_files) == 1
        content = csv_files[0].read_text()
        assert "lose" in content

    def test_log_path_property(self, tmp_path: pathlib.Path):
        s = WordleSession(log_dir=tmp_path)
        assert s.log_path.parent == tmp_path
        assert s.log_path.name.endswith(".csv")

    def test_log_path_default(self):
        s = WordleSession()
        assert "saved-log" in str(s.log_path)
        assert s.log_path.exists()


class TestGameState:
    def test_to_dict_structure(self, session: WordleSession):
        state = session.start_round()
        d = state.to_dict()
        assert d["round"] == 1
        assert d["total_rounds"] == 10
        assert d["guesses"] == []
        assert d["remaining_attempts"] == 6
        assert d["won"] is False
        assert d["lost"] is False
        assert d["over"] is False

    def test_to_dict_includes_guess_feedback(self, session: WordleSession):
        session.start_round()
        session.submit_guess("hello")
        state = session.get_state()
        d = state.to_dict()
        assert len(d["guesses"]) == 1
        assert len(d["guesses"][0]) == 5
        assert "letter" in d["guesses"][0][0]
        assert "status" in d["guesses"][0][0]
