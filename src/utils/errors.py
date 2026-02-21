"""
Centralized error handling.

All routes raise AppError instead of bare HTTPException.
This ensures consistent error response format across the API.

Usage:
    raise AppError(404, "Task not found")
    raise AppError(409, "Email already registered")
"""

from fastapi import HTTPException


class AppError(HTTPException):
    """Typed application error with consistent JSON format."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(status_code=status_code, detail={"error": message})
