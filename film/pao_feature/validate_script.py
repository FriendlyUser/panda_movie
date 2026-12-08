#!/usr/bin/env python3
"""Validate the PAO featurette shooting script (film/pao_feature).

The featurette is 30:00.00 at 24 fps: 43,200 frames, 2,880 beats, five acts
of 8,640 frames, fifteen sequences of 2,880 frames and 120 shots, S001-S120.
This check reads STORY.md and the five act files and verifies the frame math,
the timecodes, the beat grid, the action sub-beat ranges, the cue math, the
transitions, the palettes and the canonical post-awakening colour rules.

Standard library only; runs on Windows and Linux.

Usage:
    python validate_script.py [--summary] [--json]

Exit code 0 when nothing is wrong, 1 otherwise.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

# -- the film's numbers -------------------------------------------------------

FPS = 24
BEAT_FRAMES = 15  # 96 bpm
TARGET_SECONDS = 1800  # 30:00.00
TARGET_FRAMES = 43200
TARGET_BEATS = 2880
EXPECTED_ACTS = 5
EXPECTED_SEQUENCES = 15
EXPECTED_SHOTS = 120

ACT_FRAMES = 8640
SEQUENCE_FRAMES = 2880
SHOTS_PER_ACT = 24
SHOTS_PER_SEQUENCE = 8

TIME_TOLERANCE = 0.015
CUE_TOLERANCE = 0.02
MIN_SUB_BEATS = 4

ALLOWED_PALETTE = {
    "green",
    "gold",
    "cyan",
    "red",
    "earth_blue",
    "amber",
    "ash",
    "bone",
    "frost",
    "slate",
    "warm_cream",
    "sepia",
    "black",
    "starlight",
}

REQUIRED_FIELDS = (
    "Framing",
    "Camera",
    "Action",
    "Props and effects",
    "Cues",
    "Sound",
    "Transition",
    "Why",
)


# -- acts ---------------------------------------------------------------------


@dataclass(frozen=True)
class ActSpec:
    filename: str
    number: int
    start_frame: int
    end_frame: int
    first_shot: str
    last_shot: str

    @property
    def first_number(self) -> int:
        return int(self.first_shot[1:])

    @property
    def last_number(self) -> int:
        return int(self.last_shot[1:])


ACT_SPECS = (
    ActSpec("act1_earth_and_ark.md", 1, 0, 8639, "S001", "S024"),
    ActSpec("act2_sanctuary_and_farewell.md", 2, 8640, 17279, "S025", "S048"),
    ActSpec("act3_awakening_and_ruin.md", 3, 17280, 25919, "S049", "S072"),
    ActSpec("act4_the_climb_and_the_choice.md", 4, 25920, 34559, "S073", "S096"),
    ActSpec("act5_airlock_leap_and_home.md", 5, 34560, 43199, "S097", "S120"),
)


# -- exact shapes the script is written to ------------------------------------

ACT_META_RE = re.compile(
    r"<!-- act: (\d+) \| frames: (\d+)-(\d+) \| total: (\d+) \| "
    r"time: (\d{2}:\d{2}\.\d{2})-(\d{2}:\d{2}\.\d{2}) \| shots: (S\d{3})-(S\d{3}) -->"
)

SEQUENCE_LINE_RE = re.compile(
    r"## Sequence (\d+\.\d+) `([a-z0-9_]+)`: (\d+) frames, "
    r"(\d{2}:\d{2}\.\d{2}) to (\d{2}:\d{2}\.\d{2}) \(frames (\d+)-(\d+)\)"
)

SHOT_LINE_RE = re.compile(
    r"### S(\d{3}) `([a-z0-9_]+)`: (\d+) frames, "
    r"(\d{2}:\d{2}\.\d{2}) to (\d{2}:\d{2}\.\d{2}) \(frames (\d+)-(\d+)\) "
    r"\[set: ([a-z0-9_]+) \| palette: ([^\]]+)\]\s*$"
)

BULLET_RE = re.compile(r"^- \*\*(.+?)[.]\*\*(?:\s+(.*))?$")
ACTION_SPAN_RE = re.compile(r"`f(\d+)-f(\d+)`")
CUE_RE = re.compile(r"`([a-z0-9_]+)`\s+f(\d+)\s*\((\d+(?:\.\d+)?)\s*s\)")
CUT_RE = re.compile(r"`cut`\s*->\s*(S\d{3})")
DISSOLVE_RE = re.compile(r"`(dissolve|dip)`\s+(\d+(?:\.\d+)?)\s*s\s*->\s*(S\d{3})")
FADE_OUT_RE = re.compile(r"`fade_out`\s+(\d+(?:\.\d+)?)\s*s\s*->\s*END")


# -- small helpers ------------------------------------------------------------


def shot_id(number: int) -> str:
    return "S%03d" % number


def parse_timecode(value: str) -> float:
    minutes, rest = value.split(":")
    seconds, centis = rest.split(".")
    return int(minutes) * 60 + int(seconds) + int(centis) / 100.0


def format_timecode(seconds: float) -> str:
    centis = int(round(seconds * 100))
    minutes, rest = divmod(centis, 6000)
    secs, cs = divmod(rest, 100)
    return "%02d:%02d.%02d" % (minutes, secs, cs)


def frame_timecode(frame: int) -> str:
    return format_timecode(frame / FPS)


def close_time(a: float, b: float) -> bool:
    return abs(a - b) <= TIME_TOLERANCE + 1e-9


def compact_shot_ranges(numbers: list[int]) -> str:
    """S001-S003, S007 style compression of a set of shot numbers."""
    ordered = sorted(set(numbers))
    parts: list[str] = []
    start = previous = None
    for number in ordered:
        if start is None:
            start = previous = number
        elif number == previous + 1:
            previous = number
        else:
            parts.append(shot_id(start) if start == previous else "%s-%s" % (shot_id(start), shot_id(previous)))
            start = previous = number
    if start is not None:
        parts.append(shot_id(start) if start == previous else "%s-%s" % (shot_id(start), shot_id(previous)))
    return ", ".join(parts)


def parse_bullets(block: str) -> tuple[dict[str, str], list[str]]:
    """Collect ``- **Name.** text`` bullets, joining wrapped continuation lines."""
    fields: dict[str, str] = {}
    order: list[str] = []
    current: str | None = None
    for line in block.splitlines():
        match = BULLET_RE.match(line)
        if match:
            name = match.group(1).strip()
            text = (match.group(2) or "").strip()
            order.append(name)
            if name in fields:
                fields[name] = (fields[name] + " " + text).strip()
            else:
                fields[name] = text
            current = name
        elif not line.strip():
            current = None
        elif line.lstrip().startswith("#"):
            current = None
        elif line.startswith("- "):
            current = None
        elif current is not None:
            fields[current] = (fields[current] + " " + line.strip()).strip()
    return fields, order


# -- parsed records -----------------------------------------------------------


@dataclass
class Shot:
    number: int
    slug: str
    frames: int
    start_tc: float
    end_tc: float
    start_frame: int
    end_frame: int
    set_name: str
    palette: list[str]
    fields: dict[str, str]
    field_order: list[str]
    act: int
    file: str
    line: int


@dataclass
class Sequence:
    ident: str
    slug: str
    frames: int
    start_tc: float
    end_tc: float
    start_frame: int
    end_frame: int
    act: int
    file: str
    line: int
    shots: list[Shot] = field(default_factory=list)


@dataclass
class Act:
    number: int
    start_frame: int
    end_frame: int
    total: int
    start_tc: float
    end_tc: float
    first_shot: str
    last_shot: str
    file: str
    sequences: list[Sequence] = field(default_factory=list)
    shots: list[Shot] = field(default_factory=list)


# -- the check ----------------------------------------------------------------


class Validator:
    def __init__(self, base: Path) -> None:
        self.base = base
        self.errors: list[str] = []
        self.acts: list[Act] = []
        self.sequences: list[Sequence] = []
        self.shots: list[Shot] = []
        self.story_text: str | None = None
        self.transitions: dict[str, int] = {"cut": 0, "dissolve": 0, "dip": 0, "fade_out": 0}
        self.cue_total = 0
        self.span_total = 0

    # -- entry point ---------------------------------------------------------

    def run(self) -> None:
        self.read_text(self.base / "README.md", "README.md")
        self.story_text = self.read_text(self.base / "STORY.md", "STORY.md")
        for spec in ACT_SPECS:
            self.parse_act(spec)
        self.check_global()
        self.check_colours()
        self.check_story()
        self.check_transitions()

    # -- reporting -----------------------------------------------------------

    def error(self, where: str, message: str) -> None:
        self.errors.append("ERROR [%s]: %s" % (where, message))

    # -- files ---------------------------------------------------------------

    def read_text(self, path: Path, where: str) -> str | None:
        if not path.is_file():
            self.error(where, "missing file: %s" % path.name)
            return None
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            self.error(where, "not valid UTF-8 (%s)" % exc)
            return None
        except OSError as exc:
            self.error(where, "cannot read file (%s)" % exc)
            return None
        if not text.strip():
            self.error(where, "file is empty")
            return None
        return text

    # -- act files -----------------------------------------------------------

    def parse_act(self, spec: ActSpec) -> None:
        where = "act %d / %s" % (spec.number, spec.filename)
        text = self.read_text(self.base / "acts" / spec.filename, where)
        if text is None:
            return
        act = self.parse_act_metadata(text, spec, where)
        self.acts.append(act)
        self.parse_shots(text, act, where)
        self.parse_sequences(text, act, where)

        expected_ids = [shot_id(number) for number in range(spec.first_number, spec.last_number + 1)]
        actual_ids = [shot_id(shot.number) for shot in act.shots]
        if actual_ids != expected_ids:
            details: list[str] = []
            missing = [int(sid[1:]) for sid in expected_ids if sid not in actual_ids]
            extra = [int(sid[1:]) for sid in actual_ids if sid not in expected_ids]
            duplicates = sorted({sid for sid in actual_ids if actual_ids.count(sid) > 1})
            if missing:
                details.append("missing " + compact_shot_ranges(missing))
            if extra:
                details.append("unexpected " + compact_shot_ranges(extra))
            if duplicates:
                details.append("duplicated " + ", ".join(duplicates))
            if not details:
                details.append("out of order")
            self.error(where, "shots are not exactly %s-%s (%s)" % (spec.first_shot, spec.last_shot, "; ".join(details)))

        frames_total = sum(shot.frames for shot in act.shots)
        if frames_total != ACT_FRAMES:
            self.error(where, "shots add up to %d frames; expected %d" % (frames_total, ACT_FRAMES))

    def parse_act_metadata(self, text: str, spec: ActSpec, where: str) -> Act:
        act = Act(
            number=spec.number,
            start_frame=spec.start_frame,
            end_frame=spec.end_frame,
            total=ACT_FRAMES,
            start_tc=spec.start_frame / FPS,
            end_tc=(spec.end_frame + 1) / FPS,
            first_shot=spec.first_shot,
            last_shot=spec.last_shot,
            file=spec.filename,
        )
        meta_lines = [
            (index + 1, line)
            for index, line in enumerate(text.splitlines())
            if line.lstrip().startswith("<!-- act:")
        ]
        if not meta_lines:
            self.error(where, "missing act metadata comment")
            return act
        if len(meta_lines) > 1:
            self.error(where, "%d act metadata comments; expected exactly 1" % len(meta_lines))
        line_no, line = meta_lines[0]
        match = ACT_META_RE.fullmatch(line.strip())
        if match is None:
            self.error(where, "line %d: act metadata does not match the required format" % line_no)
            return act

        number = int(match.group(1))
        start_frame = int(match.group(2))
        end_frame = int(match.group(3))
        total = int(match.group(4))
        start_tc = parse_timecode(match.group(5))
        end_tc = parse_timecode(match.group(6))
        first_shot = match.group(7)
        last_shot = match.group(8)

        act.number = number
        act.start_frame = start_frame
        act.end_frame = end_frame
        act.total = total
        act.start_tc = start_tc
        act.end_tc = end_tc
        act.first_shot = first_shot
        act.last_shot = last_shot

        if number != spec.number:
            self.error(where, "act number is %d; expected %d" % (number, spec.number))
        if (start_frame, end_frame) != (spec.start_frame, spec.end_frame):
            self.error(
                where,
                "frame range is %d-%d; expected %d-%d" % (start_frame, end_frame, spec.start_frame, spec.end_frame),
            )
        if total != ACT_FRAMES:
            self.error(where, "total is %d frames; expected %d" % (total, ACT_FRAMES))
        if end_frame - start_frame + 1 != total:
            self.error(where, "frame range %d-%d does not add up to its total %d" % (start_frame, end_frame, total))
        self.check_time(where, "start timecode", start_tc, start_frame / FPS)
        self.check_time(where, "end timecode", end_tc, (end_frame + 1) / FPS)
        if (first_shot, last_shot) != (spec.first_shot, spec.last_shot):
            self.error(where, "shot range is %s-%s; expected %s-%s" % (first_shot, last_shot, spec.first_shot, spec.last_shot))
        return act

    def parse_sequences(self, text: str, act: Act, where: str) -> None:
        headers: list[tuple[int, re.Match[str]]] = []
        for index, line in enumerate(text.splitlines()):
            if not line.startswith("## Sequence"):
                continue
            match = SEQUENCE_LINE_RE.fullmatch(line.rstrip())
            if match is None:
                self.error(where, "line %d: malformed sequence header: %s" % (index + 1, line.strip()))
            else:
                headers.append((index + 1, match))
        if len(headers) != 3:
            self.error(where, "%d sequence header(s); expected 3" % len(headers))

        for ordinal, (line_no, match) in enumerate(headers, start=1):
            ident = match.group(1)
            slug = match.group(2)
            frames = int(match.group(3))
            start_tc = parse_timecode(match.group(4))
            end_tc = parse_timecode(match.group(5))
            start_frame = int(match.group(6))
            end_frame = int(match.group(7))
            seq_where = "sequence %s / %s" % (ident, act.file)

            expected_ident = "%d.%d" % (act.number, ordinal)
            if ident != expected_ident:
                self.error(seq_where, "sequence number is %s; expected %s" % (ident, expected_ident))
            if frames != SEQUENCE_FRAMES:
                self.error(seq_where, "%d frames; expected exactly %d" % (frames, SEQUENCE_FRAMES))
            if end_frame != start_frame + frames - 1:
                self.error(
                    seq_where,
                    "end frame %d != start frame %d + %d frames - 1 (= %d)"
                    % (end_frame, start_frame, frames, start_frame + frames - 1),
                )
            expected_start = act.start_frame + (ordinal - 1) * SEQUENCE_FRAMES
            if start_frame != expected_start:
                self.error(seq_where, "starts at frame %d; expected %d (sequences must be contiguous)" % (start_frame, expected_start))
            self.check_time(seq_where, "start timecode", start_tc, start_frame / FPS)
            self.check_time(seq_where, "end timecode", end_tc, (end_frame + 1) / FPS)

            shots = [shot for shot in act.shots if start_frame <= shot.start_frame <= end_frame]
            if len(shots) != SHOTS_PER_SEQUENCE:
                self.error(seq_where, "contains %d shot(s); expected %d" % (len(shots), SHOTS_PER_SEQUENCE))
            frame_sum = sum(shot.frames for shot in shots)
            if frame_sum != SEQUENCE_FRAMES:
                self.error(seq_where, "its shots add up to %d frames; expected exactly %d" % (frame_sum, SEQUENCE_FRAMES))
            if shots:
                if shots[0].start_frame != start_frame:
                    self.error(seq_where, "first shot starts at frame %d, not %d" % (shots[0].start_frame, start_frame))
                if shots[-1].end_frame != end_frame:
                    self.error(seq_where, "last shot ends at frame %d, not %d" % (shots[-1].end_frame, end_frame))

            sequence = Sequence(
                ident=ident,
                slug=slug,
                frames=frames,
                start_tc=start_tc,
                end_tc=end_tc,
                start_frame=start_frame,
                end_frame=end_frame,
                act=act.number,
                file=act.file,
                line=line_no,
                shots=shots,
            )
            act.sequences.append(sequence)
            self.sequences.append(sequence)

    def parse_shots(self, text: str, act: Act, where: str) -> None:
        lines = text.splitlines()
        headers: list[tuple[int, re.Match[str]]] = []
        for index, line in enumerate(lines):
            if not line.startswith("### S"):
                continue
            match = SHOT_LINE_RE.fullmatch(line)
            if match is None:
                self.error(where, "line %d: malformed shot header: %s" % (index + 1, line.strip()))
            else:
                headers.append((index, match))

        for index, match in headers:
            stop = len(lines)
            for ahead in range(index + 1, len(lines)):
                line = lines[ahead]
                if line.startswith("### S") or line.startswith("## ") or line.startswith("<!-- act:"):
                    stop = ahead
                    break
            block = "\n".join(lines[index + 1 : stop])
            self.parse_shot(match, block, index + 1, act)

    def parse_shot(self, match: re.Match[str], block: str, line_no: int, act: Act) -> None:
        number = int(match.group(1))
        sid = shot_id(number)
        where = "%s / %s" % (sid, act.file)

        slug = match.group(2)
        frames = int(match.group(3))
        start_tc = parse_timecode(match.group(4))
        end_tc = parse_timecode(match.group(5))
        start_frame = int(match.group(6))
        end_frame = int(match.group(7))
        set_name = match.group(8)
        palette_raw = match.group(9).strip()
        palette = [tag.strip() for tag in palette_raw.split(",")]

        if frames <= 0:
            self.error(where, "frames must be positive (got %d)" % frames)
        elif frames % BEAT_FRAMES != 0:
            self.error(where, "%d frames is not on the %d-frame beat grid" % (frames, BEAT_FRAMES))
        if end_frame != start_frame + frames - 1:
            self.error(
                where,
                "end frame %d != start frame %d + %d frames - 1 (= %d)"
                % (end_frame, start_frame, frames, start_frame + frames - 1),
            )
        self.check_time(where, "start timecode", start_tc, start_frame / FPS)
        self.check_time(where, "end timecode", end_tc, (end_frame + 1) / FPS)

        if not palette_raw:
            self.error(where, "palette is empty")
        for tag in palette:
            if not tag:
                self.error(where, "palette has an empty colour tag")
            elif tag not in ALLOWED_PALETTE:
                self.error(where, "palette colour %r is not one of the canonical colours" % tag)

        fields, order = parse_bullets(block)
        self.check_fields(where, fields, order)
        if "Action" in fields:
            self.check_action(where, fields["Action"], frames)
        if "Cues" in fields:
            self.check_cues(where, fields["Cues"], frames)

        shot = Shot(
            number=number,
            slug=slug,
            frames=frames,
            start_tc=start_tc,
            end_tc=end_tc,
            start_frame=start_frame,
            end_frame=end_frame,
            set_name=set_name,
            palette=palette,
            fields=fields,
            field_order=order,
            act=act.number,
            file=act.file,
            line=line_no,
        )
        act.shots.append(shot)
        self.shots.append(shot)

    # -- per-shot checks -----------------------------------------------------

    def check_time(self, where: str, label: str, actual: float, expected: float) -> None:
        if not close_time(actual, expected):
            self.error(
                where,
                "%s %s does not match the frame position %s"
                % (label, format_timecode(actual), format_timecode(expected)),
            )

    def check_fields(self, where: str, fields: dict[str, str], order: list[str]) -> None:
        for name in REQUIRED_FIELDS:
            if name not in fields:
                self.error(where, "missing required field - **%s.**" % name)
        seen: set[str] = set()
        for name in order:
            if name in seen:
                self.error(where, "duplicate field - **%s.**" % name)
            seen.add(name)
            if name not in REQUIRED_FIELDS:
                self.error(where, "unexpected field - **%s.**" % name)
        for name in REQUIRED_FIELDS:
            if name in fields and not fields[name].strip():
                self.error(where, "field - **%s.** is empty" % name)
        if len(order) == len(set(order)) and set(order) == set(REQUIRED_FIELDS):
            if order != list(REQUIRED_FIELDS):
                self.error(
                    where,
                    "fields are out of canonical order: %s (expected %s)"
                    % (", ".join(order), ", ".join(REQUIRED_FIELDS)),
                )

    def check_action(self, where: str, text: str, frames: int) -> None:
        spans = [(int(start), int(end)) for start, end in ACTION_SPAN_RE.findall(text)]
        self.span_total += len(spans)
        last_frame = frames - 1
        if len(spans) < MIN_SUB_BEATS:
            self.error(where, "Action has %d sub-beat span(s); at least %d are required" % (len(spans), MIN_SUB_BEATS))
        if not spans:
            return
        if spans[0][0] != 0:
            self.error(where, "first Action span starts at f%d, not f0" % spans[0][0])
        well_formed = True
        for start, end in spans:
            if start > end:
                well_formed = False
                self.error(where, "Action span f%d-f%d has its start after its end" % (start, end))
            if end > last_frame:
                self.error(where, "Action span f%d-f%d runs past the shot's last frame f%d" % (start, end, last_frame))
        if well_formed:
            for index in range(1, len(spans)):
                prev_start, prev_end = spans[index - 1]
                start, end = spans[index]
                if start == prev_end + 1:
                    continue
                if start <= prev_end:
                    self.error(where, "Action spans overlap: f%d-f%d then f%d-f%d" % (prev_start, prev_end, start, end))
                else:
                    self.error(
                        where,
                        "Action spans leave a gap: f%d-f%d then f%d-f%d (missing f%d-f%d)"
                        % (prev_start, prev_end, start, end, prev_end + 1, start - 1),
                    )
        if spans[-1][1] != last_frame:
            self.error(where, "last Action span ends at f%d, not the shot's last frame f%d" % (spans[-1][1], last_frame))

    def check_cues(self, where: str, text: str, frames: int) -> None:
        cues = [(name, int(frame), float(seconds)) for name, frame, seconds in CUE_RE.findall(text)]
        self.cue_total += len(cues)
        if not cues:
            self.error(where, "Cues has no cue tokens; at least 1 is required")
            return
        names: set[str] = set()
        for name, frame, seconds in cues:
            if name in names:
                self.error(where, "duplicate cue name %r" % name)
            names.add(name)
            if not 0 <= frame <= frames - 1:
                self.error(where, "cue %r at f%d is outside the shot (0..%d)" % (name, frame, frames - 1))
            expected = frame / FPS
            if abs(seconds - expected) > CUE_TOLERANCE + 1e-9:
                self.error(where, "cue %r says %s s but f%d is %.3f s" % (name, seconds, frame, expected))

    # -- whole-script checks -------------------------------------------------

    def check_global(self) -> None:
        if len(self.acts) != EXPECTED_ACTS:
            self.error("acts", "%d act file(s) parsed; expected %d" % (len(self.acts), EXPECTED_ACTS))

        # Shot IDs, exactly S001..S120 in order.
        expected_numbers = list(range(1, EXPECTED_SHOTS + 1))
        numbers = [shot.number for shot in self.shots]
        if numbers != expected_numbers:
            details = []
            missing = [number for number in expected_numbers if number not in numbers]
            extra = sorted({number for number in numbers if number not in expected_numbers})
            duplicates = sorted({number for number in numbers if numbers.count(number) > 1})
            if missing:
                details.append("missing " + compact_shot_ranges(missing))
            if extra:
                details.append("unexpected " + compact_shot_ranges(extra))
            if duplicates:
                details.append("duplicated " + compact_shot_ranges(duplicates))
            if not details:
                details.append("out of order")
            self.error("acts", "shot IDs are not exactly S001..S120 (%s)" % "; ".join(details))

        # Slugs unique across all 120 shots.
        seen_slugs: dict[str, str] = {}
        for shot in self.shots:
            if shot.slug in seen_slugs:
                self.error(
                    "%s / %s" % (shot_id(shot.number), shot.file),
                    "slug %r is already used by %s" % (shot.slug, seen_slugs[shot.slug]),
                )
            else:
                seen_slugs[shot.slug] = shot_id(shot.number)

        # Global frame continuity.
        previous: Shot | None = None
        for shot in self.shots:
            where = "%s / %s" % (shot_id(shot.number), shot.file)
            if previous is None:
                if shot.start_frame != 0:
                    self.error(where, "first shot starts at frame %d, not 0" % shot.start_frame)
            elif shot.start_frame != previous.end_frame + 1:
                self.error(
                    where,
                    "starts at frame %d; %s ends at %d, so it should start at %d"
                    % (shot.start_frame, shot_id(previous.number), previous.end_frame, previous.end_frame + 1),
                )
            previous = shot

        by_number = {shot.number: shot for shot in self.shots}
        last = by_number.get(EXPECTED_SHOTS)
        if last is not None and last.end_frame != TARGET_FRAMES - 1:
            self.error(
                "%s / %s" % (shot_id(EXPECTED_SHOTS), last.file),
                "ends at frame %d, not %d" % (last.end_frame, TARGET_FRAMES - 1),
            )

        total_frames = sum(shot.frames for shot in self.shots)
        if total_frames != TARGET_FRAMES:
            self.error("acts", "shots add up to %d frames; expected %d (%s)" % (total_frames, TARGET_FRAMES, format_timecode(TARGET_SECONDS)))
        elif total_frames % BEAT_FRAMES != 0 or total_frames // BEAT_FRAMES != TARGET_BEATS:
            self.error("acts", "%d frames is not %d beats of %d frames" % (total_frames, TARGET_BEATS, BEAT_FRAMES))

        # Sequences: 15 in order, contiguous, covering the whole film.
        if len(self.sequences) != EXPECTED_SEQUENCES:
            self.error("acts", "%d sequence(s) parsed; expected %d" % (len(self.sequences), EXPECTED_SEQUENCES))
        previous_sequence: Sequence | None = None
        for sequence in self.sequences:
            where = "sequence %s / %s" % (sequence.ident, sequence.file)
            if previous_sequence is None:
                if sequence.start_frame != 0:
                    self.error(where, "first sequence starts at frame %d, not 0" % sequence.start_frame)
            elif sequence.start_frame != previous_sequence.end_frame + 1:
                self.error(
                    where,
                    "starts at frame %d; sequence %s ends at %d, so it should start at %d"
                    % (sequence.start_frame, previous_sequence.ident, previous_sequence.end_frame, previous_sequence.end_frame + 1),
                )
            previous_sequence = sequence
        if previous_sequence is not None and previous_sequence.end_frame != TARGET_FRAMES - 1:
            self.error(
                "sequence %s / %s" % (previous_sequence.ident, previous_sequence.file),
                "last sequence ends at frame %d, not %d" % (previous_sequence.end_frame, TARGET_FRAMES - 1),
            )

    def check_colours(self) -> None:
        by_number = {shot.number: shot for shot in self.shots}
        for number in range(49, 84):
            shot = by_number.get(number)
            if shot is not None and "green" in shot.palette:
                self.error("%s / %s" % (shot_id(number), shot.file), "canonical colour rule: green must not appear in S049-S083")
        for number in range(49, 71):
            shot = by_number.get(number)
            if shot is None:
                continue
            for colour in ("gold", "amber", "warm_cream"):
                if colour in shot.palette:
                    self.error(
                        "%s / %s" % (shot_id(number), shot.file),
                        "canonical colour rule: %s must not appear in S049-S070" % colour,
                    )
        shot = by_number.get(71)
        if shot is not None and "gold" not in shot.palette:
            self.error("%s / %s" % (shot_id(71), shot.file), "canonical colour rule: gold must appear in S071 (the lantern lights)")
        shot = by_number.get(84)
        if shot is not None and "green" not in shot.palette:
            self.error("%s / %s" % (shot_id(84), shot.file), "canonical colour rule: green must appear in S084 (the capsule debut)")

    def check_story(self) -> None:
        if self.story_text is None:
            return
        story = self.story_text
        for spec in ACT_SPECS:
            if spec.filename not in story:
                self.error("STORY.md", "does not reference acts/%s" % spec.filename)
        if not re.search(r"\b43,?200\b", story):
            self.error("STORY.md", "does not mention 43,200 (or 43200) frames")
        if not any("120" in line and "shot" in line.lower() for line in story.splitlines()):
            self.error("STORY.md", "does not mention 120 shots")

    def check_transitions(self) -> None:
        by_number = {shot.number: shot for shot in self.shots}
        for number in range(1, EXPECTED_SHOTS + 1):
            shot = by_number.get(number)
            if shot is None:
                continue
            where = "%s / %s" % (shot_id(number), shot.file)
            text = " ".join(shot.fields.get("Transition", "").split())
            if not text:
                continue
            if number < EXPECTED_SHOTS:
                match = CUT_RE.fullmatch(text)
                if match is not None:
                    self.transitions["cut"] += 1
                    self.check_transition_target(where, match.group(1), number)
                    continue
                match = DISSOLVE_RE.fullmatch(text)
                if match is not None:
                    kind = match.group(1)
                    self.transitions[kind] += 1
                    duration = float(match.group(2))
                    self.check_transition_target(where, match.group(3), number)
                    if duration <= 0:
                        self.error(where, "%s duration must be positive (got %s s)" % (kind, match.group(2)))
                    half = max(1, round(duration * FPS / 2))
                    if half >= shot.frames:
                        self.error(
                            where,
                            "half of the %s (%d frames) does not fit in %s (%d frames)" % (kind, half, shot_id(number), shot.frames),
                        )
                    following = by_number.get(number + 1)
                    if following is not None and half >= following.frames:
                        self.error(
                            where,
                            "half of the %s (%d frames) does not fit in %s (%d frames)"
                            % (kind, half, shot_id(number + 1), following.frames),
                        )
                    continue
                self.error(
                    where,
                    "transition %r is not `cut` -> S0nn, `dissolve` N s -> S0nn or `dip` N s -> S0nn" % text,
                )
            else:
                match = FADE_OUT_RE.fullmatch(text)
                if match is None:
                    self.error(where, "final transition must be `fade_out` N s -> END (got %r)" % text)
                    continue
                self.transitions["fade_out"] += 1
                duration = float(match.group(1))
                limit = shot.frames / FPS
                if not 0 < duration <= limit:
                    self.error(where, "fade_out duration %s s must be > 0 and <= %.3f s" % (match.group(1), limit))

    def check_transition_target(self, where: str, target: str, number: int) -> None:
        expected = shot_id(number + 1)
        if target != expected:
            self.error(where, "transition targets %s; expected the next shot %s" % (target, expected))

    # -- output --------------------------------------------------------------

    def print_report(self) -> None:
        for message in self.errors:
            print(message)
        if self.errors:
            print("FAIL: %d error(s)" % len(self.errors))
        else:
            total_frames = sum(shot.frames for shot in self.shots)
            print(
                "OK: %d acts, %d sequences, %d shots, %s frames (%s), %s beats \u2014 nothing wrong"
                % (
                    len(self.acts),
                    len(self.sequences),
                    len(self.shots),
                    "{:,}".format(total_frames),
                    format_timecode(total_frames / FPS),
                    "{:,}".format(total_frames // BEAT_FRAMES),
                )
            )

    def print_summary(self) -> None:
        print()
        print("Summary")
        print("  Acts")
        print("    %-6s %-11s %7s %6s  %s" % ("Act", "Shots", "Frames", "Beats", "Time"))
        for act in self.acts:
            frames = sum(shot.frames for shot in act.shots)
            shots = "%s-%s" % (shot_id(act.shots[0].number), shot_id(act.shots[-1].number)) if act.shots else "%s-%s" % (act.first_shot, act.last_shot)
            print(
                "    %-6s %-11s %7d %6d  %s-%s"
                % (
                    "Act %d" % act.number,
                    shots,
                    frames,
                    frames // BEAT_FRAMES,
                    format_timecode(act.start_frame / FPS),
                    format_timecode((act.end_frame + 1) / FPS),
                )
            )
        print("  Sequences")
        print("    %-8s %-24s %-11s %7s %6s  %s" % ("Sequence", "Slug", "Shots", "Frames", "Beats", "Time"))
        for sequence in self.sequences:
            frames = sum(shot.frames for shot in sequence.shots)
            shots = "%s-%s" % (shot_id(sequence.shots[0].number), shot_id(sequence.shots[-1].number)) if sequence.shots else "-"
            print(
                "    %-8s %-24s %-11s %7d %6d  %s-%s"
                % (
                    sequence.ident,
                    sequence.slug,
                    shots,
                    frames,
                    frames // BEAT_FRAMES,
                    format_timecode(sequence.start_frame / FPS),
                    format_timecode((sequence.end_frame + 1) / FPS),
                )
            )
        total_frames = sum(shot.frames for shot in self.shots)
        print()
        print("  Shots: %d" % len(self.shots))
        print("  Frames: %s (%s)" % ("{:,}".format(total_frames), format_timecode(total_frames / FPS)))
        print("  Beats: %s" % "{:,}".format(total_frames // BEAT_FRAMES))
        print(
            "  Transitions: cut %d, dissolve %d, dip %d, fade_out %d"
            % (
                self.transitions["cut"],
                self.transitions["dissolve"],
                self.transitions["dip"],
                self.transitions["fade_out"],
            )
        )
        print("  Cues: %d" % self.cue_total)
        print("  Action sub-beat spans: %d" % self.span_total)

    def json_report(self) -> dict:
        total_frames = sum(shot.frames for shot in self.shots)
        return {
            "ok": not self.errors,
            "errors": self.errors,
            "acts": [
                {
                    "act": act.number,
                    "file": act.file,
                    "shot_count": len(act.shots),
                    "frames": sum(shot.frames for shot in act.shots),
                    "start_frame": act.start_frame,
                    "end_frame": act.end_frame,
                }
                for act in self.acts
            ],
            "sequences": [
                {
                    "id": sequence.ident,
                    "slug": sequence.slug,
                    "file": sequence.file,
                    "shots": [shot_id(shot.number) for shot in sequence.shots],
                    "frames": sequence.frames,
                    "start_frame": sequence.start_frame,
                    "end_frame": sequence.end_frame,
                }
                for sequence in self.sequences
            ],
            "shot_count": len(self.shots),
            "frame_total": total_frames,
            "beat_total": total_frames // BEAT_FRAMES,
            "transitions": dict(self.transitions),
            "cue_total": self.cue_total,
            "action_span_total": self.span_total,
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the PAO featurette script: STORY.md and the five act files.",
    )
    parser.add_argument("--summary", action="store_true", help="print the per-act and per-sequence table")
    parser.add_argument("--json", action="store_true", help="print a machine-readable report instead of text")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

    validator = Validator(Path(__file__).resolve().parent)
    validator.run()

    if args.json:
        print(json.dumps(validator.json_report(), indent=2))
    else:
        validator.print_report()
        if args.summary:
            validator.print_summary()

    return 0 if not validator.errors else 1


if __name__ == "__main__":
    sys.exit(main())
