from pathlib import Path

import pytest

from korean_tagging.pos_tagging_util import get_mecab_tagger, parse_mecab_output


def _line(token: str, tag: str) -> str:
    return f"{token}\t{tag},*,*,*"


def _output(*lines: str) -> str:
    return "\n".join(lines) + "\nEOS"


class TestParseMecabOutput:
    def test_single_token(self):
        output = _output(_line("안녕", "NNG"))
        assert parse_mecab_output(output, "안녕") == [("안녕", "NNG", False)]

    def test_multiple_tokens_single_eojeol_no_spaces(self):
        output = _output(_line("하", "XSV"), _line("세요", "EF"))
        assert parse_mecab_output(output, "하세요") == [
            ("하", "XSV", False),
            ("세요", "EF", False),
        ]

    def test_two_eojeols_space_after_first(self):
        output = _output(_line("안녕", "NNG"), _line("하세요", "XSV"))
        assert parse_mecab_output(output, "안녕 하세요") == [
            ("안녕", "NNG", True),
            ("하세요", "XSV", False),
        ]

    def test_space_after_every_token_except_last(self):
        output = _output(_line("가", "NNG"), _line("나", "NNG"), _line("다", "NNG"))
        assert parse_mecab_output(output, "가 나 다") == [
            ("가", "NNG", True),
            ("나", "NNG", True),
            ("다", "NNG", False),
        ]

    def test_mixed_space_and_no_space(self):
        # "나는 학생" → 나+는 form one eojeol, then space, then 학생
        output = _output(_line("나", "NP"), _line("는", "JX"), _line("학생", "NNG"))
        assert parse_mecab_output(output, "나는 학생") == [
            ("나", "NP", False),
            ("는", "JX", True),
            ("학생", "NNG", False),
        ]

    def test_compound_pos_tag_uses_first_part(self):
        # ('인', 'VCP+ETM') → tag should be 'VCP'
        output = _output(_line("인", "VCP+ETM"))
        assert parse_mecab_output(output, "인") == [("인", "VCP", False)]

    def test_strips_leading_and_trailing_whitespace_from_original(self):
        output = _output(_line("안녕", "NNG"))
        assert parse_mecab_output(output, "  안녕  ") == [("안녕", "NNG", False)]

    def test_multiple_consecutive_spaces_treated_as_single_space(self):
        # Two spaces between tokens: space_after is still True, extra space is skipped
        output = _output(_line("안녕", "NNG"), _line("하세요", "XSV"))
        assert parse_mecab_output(output, "안녕  하세요") == [
            ("안녕", "NNG", True),
            ("하세요", "XSV", False),
        ]

    def test_raises_valueerror_when_tokens_dont_match_original(self):
        output = _output(_line("다른단어", "NNG"))
        with pytest.raises(ValueError, match="cannot be reconstructed"):
            parse_mecab_output(output, "안녕")

    def test_raises_valueerror_when_original_has_extra_characters(self):
        output = _output(_line("안녕", "NNG"))
        with pytest.raises(ValueError, match="cannot be reconstructed"):
            parse_mecab_output(output, "안녕하세요")

    def test_eos_stops_parsing(self):
        # Lines after EOS must be ignored
        output = "안녕\tNNG,*\nEOS\n추가토큰\tNNG,*\n"
        assert parse_mecab_output(output, "안녕") == [("안녕", "NNG", False)]

    def test_on_large_wikipedia_cropus(self):
        # Tests that on a large Wikipedia corpus no errors are raised

        tagger = get_mecab_tagger()
        
        with Path(Path(__file__).parent, "data", "ko_wikipedia.txt").open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                mecab_output = tagger.parse(line)
                parse_mecab_output(mecab_output, line)
