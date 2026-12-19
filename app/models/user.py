from dataclasses import dataclass

VALID_ROLES = {"Student", "Faculty"}
ROLE_QUOTAS = {"Student": 3, "Faculty": 5}


@dataclass
class User:
    """User entity with role attributes and borrowing quota rules."""

    user_id: str
    name: str
    email: str
    role: str = "Student"
    active_loans: int = 0

    def __post_init__(self):
        if not self.user_id or not self.name or not self.email:
            raise ValueError("All user fields (user_id, name, email) are mandatory.")
        if self.role not in VALID_ROLES:
            raise ValueError(
                f"Invalid role '{self.role}'. Allowed roles: {', '.join(sorted(VALID_ROLES))}."
            )

    @property
    def max_quota(self):
        return ROLE_QUOTAS.get(self.role, 3)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "active_loans": self.active_loans,
        }
