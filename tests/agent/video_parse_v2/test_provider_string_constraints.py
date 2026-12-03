"""Parse output strings must stay nonblank under provider grammar matching."""

import re

import pytest
from pydantic import ValidationError

from agent.video_parse_v2.understanding.response import (
    ClipUnderstandingModelResponse,
    UnderstandingModelResponse,
)
from engine.parsev2.schemas import DialogueTextVariant, SceneEvent
from engine.parsev2.validation import IntervalRefinementResult


def _patterns(value):
    if isinstance(value, dict):
        if "pattern" in value:
            yield value["pattern"]
        for child in value.values():
            yield from _patterns(child)
    elif isinstance(value, list):
        for child in value:
            yield from _patterns(child)


@pytest.mark.parametrize("response_type", [
    UnderstandingModelResponse, ClipUnderstandingModelResponse, IntervalRefinementResult,
])
@pytest.mark.parametrize("text", [
    "两只猫坐在绿色背景前。", "Two cats on a green background.", "zh-Hans",
    "  第一行\n第二行\t ", "\n猫\n", "猫",
])
def test_provider_full_string_matching_preserves_nonblank_text(response_type, text):
    # Ark receives these schemas unchanged. Its structured decoder can match
    # the whole string, unlike JSON Schema's usual substring pattern matching.
    patterns = tuple(_patterns(response_type.model_json_schema()))
    assert patterns
    assert all(re.fullmatch(pattern, text) for pattern in patterns)


@pytest.mark.parametrize("response_type", [
    UnderstandingModelResponse, ClipUnderstandingModelResponse, IntervalRefinementResult,
])
@pytest.mark.parametrize("text", ["", " ", "\t\r\n", "\u3000\u00a0"])
def test_provider_patterns_reject_empty_and_whitespace(response_type, text):
    assert all(not re.fullmatch(pattern, text)
               for pattern in _patterns(response_type.model_json_schema()))


@pytest.mark.parametrize("text", [
    "两只猫坐在绿色背景前。", "Two cats on a green background.", "  第一行\n第二行\t ",
])
def test_validation_preserves_complete_description_camera_and_dialogue(text):
    observation = dict(movement="STATIC", timing="UNKNOWN", start_framing=text,
                       end_framing=text, visual_evidence=text)
    scene = dict(event_type="SCENE", start_seconds=0, end_seconds=9199,
                 description=text, participants=[], visible_persons=[], camera_ref=observation)
    assert SceneEvent.model_validate(scene).model_dump() == scene
    variant = dict(language="zh-Hans", role="ORIGINAL", text=text)
    assert DialogueTextVariant.model_validate(variant).model_dump() == variant


@pytest.mark.parametrize("text", ["", " ", "\t\r\n", "\u3000\u00a0"])
@pytest.mark.parametrize("field", ["description", "start_framing", "end_framing", "visual_evidence"])
def test_validation_still_rejects_blank_description_and_camera_fields(text, field):
    scene = dict(event_type="SCENE", start_seconds=0, end_seconds=9199,
                 description="两只猫", participants=[], visible_persons=[],
                 camera_ref=dict(movement="STATIC", timing="UNKNOWN", start_framing="两只猫",
                                 end_framing="两只猫", visual_evidence="固定背景"))
    if field == "description":
        scene[field] = text
    else:
        scene["camera_ref"][field] = text
    with pytest.raises(ValidationError):
        SceneEvent.model_validate(scene)


def test_camera_observation_length_limit_is_unchanged():
    scene = dict(event_type="SCENE", start_seconds=0, end_seconds=9199,
                 description="两只猫", participants=[], visible_persons=[],
                 camera_ref=dict(movement="STATIC", timing="UNKNOWN", start_framing="猫" * 241,
                                 end_framing="两只猫", visual_evidence="固定背景"))
    with pytest.raises(ValidationError, match="at most 240"):
        SceneEvent.model_validate(scene)
