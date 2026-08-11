import json
from phe import paillier

# ─────────────────────────────────────────────────────────────
# Encryption & Decryption
# ─────────────────────────────────────────────────────────────

def encrypt_value(pub_key: paillier.PaillierPublicKey, value: float) -> paillier.EncryptedNumber:
    """Encrypt a float/int value."""
    return pub_key.encrypt(float(value))

def decrypt_value(priv_key: paillier.PaillierPrivateKey, encrypted_value: paillier.EncryptedNumber) -> float:
    """Decrypt a Paillier EncryptedNumber."""
    return priv_key.decrypt(encrypted_value)

def serialize_encrypted_number(encrypted_number: paillier.EncryptedNumber) -> str:
    """Serialize encrypted number to string for DB storage."""
    # We store ciphertext and exponent as strings
    return json.dumps({
        'c': str(encrypted_number.ciphertext()),
        'e': encrypted_number.exponent
    })

def deserialize_encrypted_number(pub_key: paillier.PaillierPublicKey, enc_json: str) -> paillier.EncryptedNumber:
    """Deserialize string back to EncryptedNumber."""
    if not enc_json or not enc_json.startswith('{'):
        raise ValueError("Invalid encrypted JSON string")
    data = json.loads(enc_json)
    return paillier.EncryptedNumber(pub_key, int(data['c']), int(data['e']))

# ─────────────────────────────────────────────────────────────
# Homomorphic Math Operations
# ─────────────────────────────────────────────────────────────

def homomorphic_delta(ct_val2: paillier.EncryptedNumber, ct_val1: paillier.EncryptedNumber) -> paillier.EncryptedNumber:
    """Calculate V2 - V1 homomorphically."""
    # Paillier supports addition. To subtract, we multiply by -1 then add.
    # ct_val2 - ct_val1 = ct_val2 + (ct_val1 * -1)
    return ct_val2 + (ct_val1 * -1)

def homomorphic_risk_scoring(delta_sog: paillier.EncryptedNumber, rot: paillier.EncryptedNumber) -> paillier.EncryptedNumber:
    """
    Calculate an encrypted risk score dynamically without decrytion.
    Formula: Risk = (Delta SOG * 1.5) + (ROT * 1.0)
    Note: Both deltas could be negative. We can't do homomorphic abs() natively,
    but we will let the Admin handle absolute value post-decryption.
    """
    return (delta_sog * 1.5) + (rot * 1.0)
