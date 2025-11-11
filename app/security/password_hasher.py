import bcrypt
from typing import Tuple


class PasswordHasher:
    def hash_password(self, password: str) -> Tuple[str, str]:
        """
        Hash a password using bcrypt and return (hashed_password, salt)
        """
        # Generate a salt
        salt = bcrypt.gensalt()
        # Hash the password with the salt
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8"), salt.decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str, salt: str) -> bool:
        """
        Verify a password against its hash using the provided salt
        """
        # Convert salt back to bytes
        salt_bytes = salt.encode("utf-8")
        # Recreate hash from plain password and salt
        recreated_hash = bcrypt.hashpw(plain_password.encode("utf-8"), salt_bytes)
        return recreated_hash.decode("utf-8") == hashed_password