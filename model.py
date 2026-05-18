import re
import getpass
import mariadb

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from cryptography.fernet import Fernet


class PasswordManager:

    def __init__(self):

        self.user_name = ""
        self.password = ""

        self.ph = PasswordHasher()

        # Generate this ONCE and keep it safe
        self.key = b"EYZlwTQfmfKm3m76i4ta0-b91A2AwBDSARXaq6cWgBs="

        self.cipher = Fernet(self.key)

    # DATABASE CONNECTION

    def get_connection(self):

        return mariadb.connect(
            host="localhost",
            user="root",
            password="YourStrongPassword",
            database="myapp"
        )

    # USER INPUT

    def get_userdata(self):

        self.user_name = input("Enter username: ").strip()

        password = getpass.getpass("Enter password: ")
        confirm_password = getpass.getpass("Confirm password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return False

        self.password = password

        return True

    # PASSWORD STRENGTH CHECK

    def check_strength(self):

        password = self.password

        if len(password) < 8:
            print("Password must be at least 8 characters.")
            return False

        if not re.search(r"[a-z]", password):
            print("Password must contain lowercase letters.")
            return False

        if not re.search(r"[A-Z]", password):
            print("Password must contain uppercase letters.")
            return False

        if not re.search(r"[0-9]", password):
            print("Password must contain numbers.")
            return False

        if not re.search(r"[~!@#$%^&*()_+=-]", password):
            print("Password must contain special characters.")
            return False

        print("Password is strong.")

        return True

    # HASH PASSWORD

    def hash_password(self):

        return self.ph.hash(self.password)

    # SAVE USER TO DATABASE

    def save_user(self):

        hashed_password = self.hash_password()

        conn = self.get_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO users(username, password)
                VALUES (?, ?)
            """, (self.user_name, hashed_password))

            conn.commit()

            print("User registered successfully.")

        except mariadb.Error as e:

            print(f"Database error: {e}")

        finally:

            conn.close()

    # RETRIEVE HASHED PASSWORD

    def retrieve_password(self):

        conn = self.get_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT password
                FROM users
                WHERE username = ?
            """, (self.user_name,))

            result = cursor.fetchone()

            if result:
                return result[0]

            return None

        finally:

            conn.close()

    # VERIFY LOGIN PASSWORD

    def verify_password(self, entered_password):

        stored_hash = self.retrieve_password()

        if not stored_hash:
            print("User not found.")
            return False

        try:

            self.ph.verify(stored_hash, entered_password)

            print("Login successful.")

            return True

        except VerifyMismatchError:

            print("Incorrect password.")

            return False

    # GET USER ID

    def get_user_id(self):

        conn = self.get_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT id
                FROM users
                WHERE username = ?
            """, (self.user_name,))

            result = cursor.fetchone()

            if result:
                return result[0]

            return None

        finally:

            conn.close()

    # SAVE PASSWORD ENTRY

    def save_password_entry(
        self,
        website,
        account_username,
        password
    ):

        user_id = self.get_user_id()

        if not user_id:
            print("User not found.")
            return

        # ENCRYPT PASSWORD
        encrypted_password = self.cipher.encrypt(
            password.encode()
        ).decode()

        conn = self.get_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO vault_entries
                (
                    user_id,
                    website,
                    account_username,
                    encrypted_password
                )
                VALUES (?, ?, ?, ?)
            """, (
                user_id,
                website,
                account_username,
                encrypted_password
            ))

            conn.commit()

            print("Password entry saved successfully.")

        except mariadb.Error as e:

            print(f"Database error: {e}")

        finally:

            conn.close()

    # GET SAVED PASSWORDS

    def get_saved_passwords(self):

        user_id = self.get_user_id()

        if not user_id:
            print("User not found.")
            return []

        conn = self.get_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    website,
                    account_username,
                    encrypted_password
                FROM vault_entries
                WHERE user_id = ?
            """, (user_id,))

            entries = cursor.fetchall()

            decrypted_entries = []

            for entry in entries:

                decrypted_password = self.cipher.decrypt(
                    entry[2].encode()
                ).decode()

                decrypted_entries.append(
                    (
                        entry[0],
                        entry[1],
                        decrypted_password
                    )
                )

            return decrypted_entries

        finally:

            conn.close()