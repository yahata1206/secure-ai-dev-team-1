from dataclasses import dataclass
from enum import Enum
import logging
import sqlite3


logger = logging.getLogger(__name__)


class SearchStatus(Enum):
    OK = "ok"
    INVALID_INPUT = "invalid_input"
    NO_RESULTS = "no_results"
    FORBIDDEN = "forbidden"
    SYSTEM_ERROR = "system_error"


@dataclass(frozen=True)
class AuthContext:
    """Server-established authentication and authorization context."""

    role: str
    authorized_department_id: int | None


@dataclass(frozen=True)
class EmployeeSummary:
    name: str
    business_email: str


@dataclass(frozen=True)
class SearchResult:
    status: SearchStatus
    employees: tuple[EmployeeSummary, ...] = ()


def search_employees(
    connection: sqlite3.Connection,
    auth: AuthContext | None,
    search_name: str,
    count: int,
) -> SearchResult:
    """Search names only within the department authorized by the server."""

    if (
        not isinstance(search_name, str)
        or not search_name.strip()
        or type(count) is not int
        or not 1 <= count <= 100
    ):
        return SearchResult(SearchStatus.INVALID_INPUT)

    if (
        auth is None
        or auth.role != "employee"
        or auth.authorized_department_id is None
    ):
        return SearchResult(SearchStatus.FORBIDDEN)

    try:
        escaped_name = (
            search_name.strip()
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )

        rows = connection.execute(
            """
            SELECT full_name, business_email
            FROM employees
            WHERE department_id = ?
              AND full_name LIKE ? ESCAPE '\\'
            ORDER BY full_name, business_email
            LIMIT ?
            """,
            (
                auth.authorized_department_id,
                f"%{escaped_name}%",
                count,
            ),
        ).fetchall()

        if not rows:
            return SearchResult(SearchStatus.NO_RESULTS)

        return SearchResult(
            status=SearchStatus.OK,
            employees=tuple(
                EmployeeSummary(name=row[0], business_email=row[1])
                for row in rows
            ),
        )

    except Exception:
        # Deliberately do not log search terms, department IDs, SQL parameters,
        # or exception details that could expose personal information.
        logger.error("employee_search_failed")
        return SearchResult(SearchStatus.SYSTEM_ERROR)
