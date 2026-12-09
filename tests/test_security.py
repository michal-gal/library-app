from library.security import hash_password, verify_password


def test_security_hash_is_different_than_password():
    assert hash_password("password") != "password"

def test_security_verifies_correct_password():
    password = "password"
    hashed_password = hash_password(password)
    assert verify_password(password, hashed_password)

def test_security_verifies_incorrect_password():
    password = "password"
    hashed_password = hash_password(password)
    assert not verify_password("other_password", hashed_password)


def test_security_same_password_gives_different_hashes():
    password = "password"
    hashed_password1 = hash_password(password)
    hashed_password2 = hash_password(password)
    assert verify_password(password, hashed_password1)
    assert verify_password(password, hashed_password2)
    assert hashed_password1 != hashed_password2




    

