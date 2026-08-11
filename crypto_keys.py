import json
from phe import paillier
import os

KEYS_FILE = 'database/paillier_keys.json'

def generate_keys(n_length=1024):
    """Generate a Paillier keypair."""
    public_key, private_key = paillier.generate_paillier_keypair(n_length=n_length)
    return public_key, private_key

def serialize_public_key(public_key):
    """Convert public key to JSON string."""
    return json.dumps({'n': public_key.n})

def deserialize_public_key(pub_json):
    """Convert JSON string to public key."""
    if not pub_json: return None
    data = json.loads(pub_json)
    return paillier.PaillierPublicKey(n=int(data['n']))

def serialize_private_key(public_key, private_key):
    """Convert private key to JSON string (requires public key components)."""
    return json.dumps({
        'p': private_key.p,
        'q': private_key.q,
        'n': public_key.n
    })

def deserialize_private_key(priv_json):
    """Convert JSON string to private key and public key."""
    if not priv_json: return None, None
    data = json.loads(priv_json)
    pub_key = paillier.PaillierPublicKey(n=int(data['n']))
    priv_key = paillier.PaillierPrivateKey(public_key=pub_key, p=int(data['p']), q=int(data['q']))
    return pub_key, priv_key

def get_or_create_default_keys():
    """Load keys from file or generate if not exists (for demo purposes)."""
    if os.path.exists(KEYS_FILE):
        with open(KEYS_FILE, 'r') as f:
            data = json.load(f)
            pub, priv = deserialize_private_key(data['private_key'])
            return pub, data['private_key'] # return pub_key obj and priv_key json string
    else:
        print("[Crypto] Generating new Paillier keys (this might take a few seconds)...")
        pub, priv = generate_keys(1024)
        priv_json = serialize_private_key(pub, priv)
        pub_json = serialize_public_key(pub)
        os.makedirs(os.path.dirname(KEYS_FILE), exist_ok=True)
        with open(KEYS_FILE, 'w') as f:
            json.dump({'public_key': pub_json, 'private_key': priv_json}, f)
        return pub, priv_json
