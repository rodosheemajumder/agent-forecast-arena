import hashlib, hmac, os, time

def hash_password(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)

def sign(text):
    return hmac.new(os.environ["SECRET_KEY"].encode(), text.encode(), "sha256").hexdigest()

def make_token(user):
    body = f"{user}:{int(time.time()) + 86400}"
    return f"{body}:{sign(body)}"

def valid(token):
    try:
        user, expires, sig = token.split(":")
        return hmac.compare_digest(sig, sign(f"{user}:{expires}")) and int(expires) > time.time()
    except (ValueError, TypeError):
        return False