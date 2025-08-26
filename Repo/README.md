# sqlfmt

[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Imports: isort](https://img.shields.io/badge/%20imports-isort-%231674b1?style=flat&labelColor=ef8336)](https://pycqa.github.io/isort/)
[![Checked with mypy](http://www.mypy-lang.org/static/mypy_badge.svg)](http://mypy-lang.org/)

sqlfmt is an opinionated CLI tool that formats your dbt sql files. It is similar in nature to black, gofmt, 
and rustfmt.

sqlfmt is not configurable, except for line length. It enforces a single style. sqlfmt maintains comments and some extra newlines, but largely ignores all indentation and line breaks in the input file.

sqlfmt is not a linter. It does not parse your code; it just tokenizes it and tracks a small subset of tokens that impact formatting. This lets us "do one thing and do it well:" sqlfmt is very fast, and easier to extend than linters that need a full sql grammar.

sqlfmt is designed to work with sql files that contain jinja tags and blocks. It formats the code that users look at, and therefore doesn't need to know anything about what happens after the templates are rendered.

# Trun 1: Model A response

## Understanding of Requirements

### Current State Analysis:

1. **Parser (`parser.py`)**:
- Contains broken implementations - the `tokens` property returns fake tokens, and `__str__` prepends "BROKEN" to output
- The `Query` class should parse SQL into lines and tokens
- Needs to properly implement tokenization and formatting

2. **Line (`line.py`)**:
- Has inverted depth calculations in `append_token` method
- Wrong depth changes in bracket closing logic
- The `__str__` method adds extra padding ("  " + content + "  ")
- Missing bracket matching validation

3. **Splitter (`splitter.py`)**:
- The `maybe_split` method returns fake lines instead of properly splitting
- Should split long lines based on depth changes, commas, and comments

4. **Merger (`merger.py`)**:
- Has a broken length check (line 128: `if len(merged_line) <= -1`)
- Should merge lines back together when they fit within the line length limit

5. **Formatter (`formatter.py`)**:
- Orchestrates the pipeline but doesn't properly return merged lines
- Should use the merger results instead of ignoring them

6. **API (`api.py`)**:
- Entry point for formatting, seems mostly correct

### Expected Functionality from Tests:

1. **Parser Tests**:
- Should parse SQL into proper tokens with correct types, positions, and values
- Should calculate proper line depths for indentation
- Should handle CTEs, CASE statements, and nested expressions
- Should format whitespace correctly (strip leading spaces)
- Should handle error tokens (like backticks in Postgres)

2. **Line Tests**:
- Lines should track depth, change in depth, and open brackets
- Should properly convert tokens to formatted output

3. **Splitter Tests**:
- Should split lines at depth changes (keywords, brackets)
- Should handle nested structures with proper indentation
- Should split one-liners into multiple lines

4. **Merger Tests**:
- Should merge split lines back together when they fit
- Should handle nested function calls
- Should merge entire CTEs when possible
- Should respect the line length limit

## Proposed Implementation Approach:

### Phase 1: Fix Core Issues
1. **Fix `parser.py`**:
- Remove the fake token generation in the `tokens` property
- Fix the `__str__` method to not prepend "BROKEN"

2. **Fix `line.py`**:
- Correct the depth calculation logic in `append_token`
- Fix bracket matching in `calculate_depth`
- Fix the `__str__` method to not add extra padding

3. **Fix `splitter.py`**:
- Implement proper line splitting in `maybe_split`
- Use the existing `split` method logic

4. **Fix `merger.py`**:
- Fix the line length check
- Ensure merged lines are properly returned

5. **Fix `formatter.py`**:
- Use the merger results instead of ignoring them

### Phase 2: Handle Edge Cases
1. Fix PostgreSQL dialect for CASE statements and empty lines
2. Ensure proper handling of CTEs
3. Handle nested expressions correctly

### Phase 3: Testing and Refinement
1. Run tests iteratively to ensure all functionality works
2. Handle any edge cases that arise

The pipeline architecture follows this flow:
1. **Parser**: Source SQL → Tokens → Lines with Nodes
2. **Splitter**: Lines → Split Lines (based on depth, commas, comments)
3. **Merger**: Split Lines → Merged Lines (when they fit within line length)
4. **Formatter**: Orchestrates the pipeline

Would you like me to begin implementing these fixes?
