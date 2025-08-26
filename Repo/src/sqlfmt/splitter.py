from dataclasses import dataclass
from typing import Iterator, Optional

from sqlfmt.line import Line
from sqlfmt.mode import Mode
from sqlfmt.token import TokenType


@dataclass
class LineSplitter:
    mode: Mode

    def maybe_split(self, line: Line) -> Iterator[Line]:
        """
        Evaluates a line for splitting. If line matches criteria for splitting,
        yields new lines; otherwise yields original line

        TODO: MAKE THIS LOGIC MORE MODULAR AND CLEAR
        """
        MAX_LENGTH = self.mode.line_length

        # don't split lines without nodes
        if not line.nodes:
            yield line
            return

        # if we have a comment, split on comment
        if line.ends_with_comment:
            yield from self.split(line, "comment")
        # Choose between depth split and comma split based on which comes first
        elif line.depth_split is not None and line.first_comma is not None:
            if line.first_comma < line.depth_split:
                yield from self.split(line, "comma")
            else:
                yield from self.split(line, "depth")
        # if we only have a depth split, use it
        elif line.depth_split is not None:
            yield from self.split(line, "depth")
        # if we only have commas, split on those
        elif line.first_comma is not None:
            yield from self.split(line, "comma")
        else:
            # can't split this line
            yield line

    def split(self, line: Line, kind: str = "depth") -> Iterator[Line]:
        """
        Split this line according to the kind dictated, using the
        highest priority token of each kind. Yields new lines.
        """
        if kind in ("depth", "comment"):
            if not line.depth_split:
                yield line
            else:
                yield from self.split_at_index(line, line.depth_split)
        elif kind == "comma":
            if not line.first_comma:
                yield line
            else:
                yield from self.split_at_index(line, line.first_comma)
        else:
            yield line

    def split_at_index(self, line: Line, index: int) -> Iterator[Line]:
        """
        Split a line before nodes[index]. Recursively maybe_split
        resulting lines. Yields new lines
        """
        assert index > 0, "Cannot split at start of line!"
        head, tail = line.nodes[:index], line.nodes[index:]

        # if we're splitting on a comment, we want the standalone comment
        # line to come first, before the code it is commenting
        comment_line: Optional[Line] = None
        if tail and tail[0].token.type == TokenType.COMMENT:
            comment_line = Line.from_nodes(
                source_string=line.source_string,
                previous_node=line.previous_node,
                nodes=tail,
            )
            yield comment_line

        head_line = Line.from_nodes(
            source_string=line.source_string,
            previous_node=tail[-1] if comment_line else line.previous_node,
            nodes=head,
        )

        # Only append newline if the last node isn't already a newline
        if not head_line.nodes or head_line.nodes[-1].token.type != TokenType.NEWLINE:
            head_line.append_newline()

        yield head_line

        if not comment_line and tail:
            # Skip if tail only contains newlines
            non_newline_tail = [n for n in tail if n.token.type != TokenType.NEWLINE]
            if non_newline_tail:
                # Use the last node from head (before we added newline) as previous_node
                prev_node = head[-1] if head else line.previous_node
                tail_line = Line.from_nodes(
                    source_string=line.source_string,
                    previous_node=prev_node,
                    nodes=tail,
                )
                yield from self.maybe_split(tail_line)
