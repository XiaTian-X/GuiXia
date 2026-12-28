#!/usr/bin/env python3
"""Map source spans around inserted cards at original speed (display standard, Appendix D)."""

import argparse
from bisect import bisect_left, bisect_right
import json
import re


MAX_DECIMAL_CHARS = 64
MAX_ENTRIES = 4096  # per option: --card and --span
MAX_PIECES = 16384  # actual emitted source pieces across the requested spans


class SingleDuration(argparse.Action):
    def __call__(self, parser, namespace, value, option_string=None):
        if getattr(namespace, self.dest, None) is not None:
            parser.error("--duration must be supplied exactly once")
        setattr(namespace, self.dest, value)


class LimitedPairs(argparse.Action):
    def __call__(self, parser, namespace, value, option_string=None):
        pairs = getattr(namespace, self.dest, None)
        if pairs is None:
            pairs = []
            setattr(namespace, self.dest, pairs)
        if len(pairs) >= MAX_ENTRIES:
            parser.error(f"--{self.dest} supports at most {MAX_ENTRIES} entries per run")
        pairs.append(value)


def decimal_seconds(value):
    if len(value) > MAX_DECIMAL_CHARS:
        raise argparse.ArgumentTypeError(f"decimal seconds must be at most {MAX_DECIMAL_CHARS} characters")
    if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", value):
        raise argparse.ArgumentTypeError(f"expected nonnegative decimal seconds, got {value!r}")
    return value


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False,
        epilog=(f"Per run: up to {MAX_DECIMAL_CHARS} characters per value, "
                f"{MAX_ENTRIES} cards, {MAX_ENTRIES} spans and {MAX_PIECES} output pieces."),
    )
    parser.add_argument("--duration", required=True, action=SingleDuration, type=decimal_seconds,
                        help="source duration in seconds")
    parser.add_argument("--card", nargs=2, action=LimitedPairs, type=decimal_seconds,
                        metavar=("AT", "DURATION"), help="insert a card at a source time; repeatable")
    parser.add_argument("--span", nargs=2, action=LimitedPairs, type=decimal_seconds,
                        metavar=("START", "END"), help="map a half-open source span; defaults to the full source")
    args = parser.parse_args()
    card_args = args.card or []
    span_args = args.span or [("0", args.duration)]
    values = [args.duration] + [v for pair in card_args + span_args for v in pair]
    places = max(len(v.partition(".")[2]) for v in values)

    # A shared decimal tick avoids frame assumptions and floating-point rounding.
    def ticks(value):
        whole, _, fraction = value.partition(".")
        return int((whole or "0") + fraction.ljust(places, "0"))

    def seconds(value):
        if not places:
            return str(value)
        digits = str(value).zfill(places + 1)
        return (digits[:-places] + "." + digits[-places:]).rstrip("0").rstrip(".")

    def span(start, end):
        return [seconds(start), seconds(end)]

    duration = ticks(args.duration)
    if duration <= 0:
        parser.error("--duration must be positive")
    cards = []
    for index, (at, length) in enumerate(card_args, 1):
        at, length = ticks(at), ticks(length)
        if at > duration or length <= 0:
            parser.error(f"--card #{index} requires 0 <= AT <= source duration and DURATION > 0")
        cards.append((at, index, length))

    source_cursor = 0
    added = 0
    content = []
    mapped_cards = []
    # index preserves the caller's order when several cards share a source time.
    for at, index, length in sorted(cards):
        if source_cursor < at:
            content.append((source_cursor, at, added))
        mapped_cards.append({"input_order": index, "source_at": seconds(at),
                             "duration": seconds(length), "output_range": span(at + added, at + added + length)})
        added += length
        source_cursor = at
    if source_cursor < duration:
        content.append((source_cursor, duration, added))

    # Nonempty source segments tile [0, duration). Select only the segments
    # intersecting each requested half-open span; head/tail or same-time cards
    # must not introduce extra pieces. Check the whole budget before building JSON.
    segment_ends = [right for _, right, _ in content]
    validated = []
    piece_count = 0
    for index, (start, end) in enumerate(span_args, 1):
        start, end = ticks(start), ticks(end)
        if not 0 <= start < end <= duration:
            parser.error(f"--span #{index} requires 0 <= START < END <= source duration")
        first = bisect_right(segment_ends, start)
        stop = bisect_left(segment_ends, end) + 1
        piece_count += stop - first
        if piece_count > MAX_PIECES:
            parser.error(f"requested spans produce more than {MAX_PIECES} output pieces; split the span queries")
        validated.append((start, end, first, stop))

    mapped_spans = []
    for start, end, first, stop in validated:
        pieces = []
        for segment in range(first, stop):
            left, right, offset = content[segment]
            low, high = max(start, left), min(end, right)
            pieces.append({"source_range": span(low, high),
                           "output_range": span(low + offset, high + offset)})
        mapped_spans.append({"source_range": span(start, end), "pieces": pieces})

    print(json.dumps({"unit": "seconds", "interval": "[start,end)", "source_duration": seconds(duration),
                      "output_duration": seconds(duration + added), "cards": mapped_cards,
                      "spans": mapped_spans}, indent=2))


if __name__ == "__main__":
    main()
