import hashlib
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class Security:
    @staticmethod
    def hash_password(password, salt=None):
        if salt is None:
            salt = os.urandom(16)
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return salt, pwd_hash

    @staticmethod
    def verify_password(stored_salt, stored_hash, provided_password):
        _, pwd_hash = Security.hash_password(provided_password, stored_salt)
        return pwd_hash == stored_hash

    @staticmethod
    def generate_key(master_password, salt):
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(master_password.encode()))
        return key

    @staticmethod
    def encrypt(data, key):
        f = Fernet(key)
        return f.encrypt(data.encode()).decode()

    @staticmethod
    def decrypt(encrypted_data, key):
        f = Fernet(key)
        try:
            return f.decrypt(encrypted_data.encode()).decode()
        except Exception:
            return None

    @staticmethod
    def get_password_strength(password):
        if not password:
            return 0, "Empty", "#bdc3c7"
            
        score = 0
        if len(password) >= 8: score += 1
        if any(c.islower() for c in password): score += 1
        if any(c.isupper() for c in password): score += 1
        if any(c.isdigit() for c in password): score += 1
        if any(c in "!@#$%^&*()-_=+[]{}|;:,.<>?/" for c in password): score += 1
        
        if score <= 2: return score, "Weak", "#e74c3c"
        if score <= 4: return score, "Medium", "#f39c12"
        return score, "Strong", "#2ecc71"
