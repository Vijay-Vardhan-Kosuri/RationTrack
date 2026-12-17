from apps.common.utils import generate_reference_code, hash_aadhaar_token, mask_aadhaar

def test_mask_aadhaar_hides_first_eight_digits():
    assert mask_aadhaar("999900001234") == "XXXX-XXXX-1234"
    assert mask_aadhaar("123") == "XXXX-XXXX-0000"

def test_hash_aadhaar_token_is_deterministic_and_not_plaintext():
    raw = "999900001234"
    digest = hash_aadhaar_token(raw)
    assert len(digest) == 64
    assert raw not in digest
    assert digest == hash_aadhaar_token("9999-0000-1234")

def test_generate_reference_code_prefix():
    code = generate_reference_code("DIST")
    assert code.startswith("DIST-")
