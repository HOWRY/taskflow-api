# TaskFlow Code Review

Perform a thorough code review of the files modified in the last git commit.

## Review Checklist

1. **Security**: Check for SQL injection, auth bypass, unvalidated input, exposed secrets
2. **Error handling**: Ensure AppError is used (not bare HTTPException), all edge cases handled
3. **Type safety**: All functions have type hints, Pydantic models are properly typed
4. **Tests**: Are new endpoints covered? Are edge cases tested?
5. **Repository pattern**: DB access only through repository classes
6. **Async correctness**: No blocking I/O in async functions

## Output Format

Respond with a structured Markdown report:

```
## Code Review Report

### Files Changed
- List modified files

### Issues Found
For each issue:
**[SEVERITY: HIGH/MEDIUM/LOW]** `file.py:line` — Description

### Suggestions
- Optional improvements (not blocking)

### Summary
Overall assessment and whether the changes are ready to merge.
```
