"""Regression tests for __INITIAL_STATE__ HTML parsing."""

import pytest

from xhs_cli.exceptions import XhsApiError
from xhs_cli.html_parser import extract_note_from_html, parse_initial_state


class TestParseInitialState:
    def test_parses_undefined_in_array_and_void_zero(self):
        html = (
            "<script>window.__INITIAL_STATE__="
            '{"note":{"noteDetailMap":{"n1":{"note":{"noteId":"n1","title":"Hello"}}}},'
            '"items":[undefined,"ok",void 0],"meta":{"cursor":void 0,"next":undefined}}'
            "</script>"
        )
        state = parse_initial_state(html)
        assert state["items"] == [None, "ok", None]
        assert state["meta"] == {"cursor": None, "next": None}
        assert state["note"]["noteDetailMap"]["n1"]["note"]["title"] == "Hello"

    def test_parses_trailing_semicolon_and_following_statement(self):
        html = (
            "<script>window.__INITIAL_STATE__ = "
            '{"note":{"noteDetailMap":{"n2":{"note":{"noteId":"n2","title":"T2"}}}}};'
            "(function(){window.__EXTRA__=1;})();"
            "</script>"
        )
        data = extract_note_from_html(html, "n2")
        assert data["items"][0]["note_card"]["title"] == "T2"

    def test_preserves_undefined_inside_json_strings(self):
        html = (
            "<script>window.__INITIAL_STATE__="
            '{"note":{"noteDetailMap":{"n3":{"note":{"noteId":"n3",'
            '"desc":"example: undefined, undefined and void 0"}}}}}'
            "</script>"
        )
        state = parse_initial_state(html)
        desc = state["note"]["noteDetailMap"]["n3"]["note"]["desc"]
        assert desc == "example: undefined, undefined and void 0"

    def test_handles_null_note_section_with_api_error(self):
        html = '<script>window.__INITIAL_STATE__={"note":undefined}</script>'
        with pytest.raises(XhsApiError, match="Note not found"):
            extract_note_from_html(html, "missing-id")
