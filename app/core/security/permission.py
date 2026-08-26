# from fastapi import Depends
# from app.core.exceptions import AuthorizationError
# from app.core.dependencies import get_current_user
# from app.database.models import User

# class RoleChecker:
#     def __init__(self, allowed_roles: list[str]):
#         self.allowed_roles = allowed_roles

#     def __call__(self, current_user: User = Depends(get_current_user)) -> User:
#         # Hierarchy shortcut logic: SuperAdmin bypasses checks
#         if current_user.role == "SuperAdmin":
#             return current_user
#         if current_user.role not in self.allowed_roles:
#             raise AuthorizationError(message="Resource access unauthorized for your role footprint.")
#         return current_user