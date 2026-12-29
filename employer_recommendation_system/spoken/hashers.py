"""
Password format of the main site and of the test sites (Moodle): MD5 without a salt.
Django 5.1 removed this hasher, but the main site's table auth_user holds millions of
passwords in this format, and the ILW test site can only read this one.
"""
import hashlib

from django.contrib.auth.hashers import BasePasswordHasher, mask_hash
from django.utils.crypto import constant_time_compare


class UnsaltedMD5PasswordHasher(BasePasswordHasher):
    algorithm = 'unsalted_md5'

    def salt(self):
        return ''

    def encode(self, password, salt=''):
        return hashlib.md5(password.encode()).hexdigest()

    def decode(self, encoded):
        return {
            'algorithm': self.algorithm,
            'hash': encoded[5:] if encoded.startswith('md5$$') else encoded,
            'salt': None,
        }

    def verify(self, password, encoded):
        return constant_time_compare(self.decode(encoded)['hash'], self.encode(password))

    def safe_summary(self, encoded):
        return {'algorithm': self.algorithm, 'hash': mask_hash(self.decode(encoded)['hash'], show=3)}

    def harden_runtime(self, password, encoded):
        pass


def make_spoken_password(password):
    """Password for the main site's table auth_user."""
    return UnsaltedMD5PasswordHasher().encode(password)
