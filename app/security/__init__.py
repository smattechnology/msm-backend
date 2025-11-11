from cryptography.fernet import Fernet

from app.core.config import settings


def encrypt_string(plain_text: str) -> str:
    """
    Encrypt a string and return a base64 encoded ciphertext.
    """
    if not isinstance(plain_text, str):
        raise TypeError("Input must be a string.")
    cipher = Fernet(settings.SECRET_KEY.encode())
    encrypted = cipher.encrypt(plain_text.encode())
    return encrypted.decode()


def decrypt_string(cipher_text: str) -> str:
    """
    Decrypt a previously encrypted string.
    """
    if not isinstance(cipher_text, str):
        raise TypeError("Input must be a string.")
    cipher = Fernet(settings.SECRET_KEY.encode())
    decrypted = cipher.decrypt(cipher_text.encode())
    return decrypted.decode()