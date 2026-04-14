import os
import base64
import logging
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

# Configure logging for step-by-step terminal output
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [CRYPTO ENGINE] - %(message)s')
logger = logging.getLogger(__name__)

logger.info("Generating static RSA-2048 keypair for Demonstration...")
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
    backend=default_backend()
)
public_key = private_key.public_key()
logger.info("RSA keypair generated securely.")

def generate_aes_key():
    logger.info("Generating Fast 128-bit AES Symmetric Key...")
    return os.urandom(16)

def encrypt_message(message: str):
    logger.info("\n========== STARTING HYBRID ENCRYPTION ALICE ==========")
    logger.info(f"Original Message Size: {len(message)} characters")
    
    # 1. Generate AES key and IV
    aes_key = generate_aes_key()
    iv = os.urandom(12)  # 96-bit IV for GCM
    logger.info(f"Generated 96-bit IV: {iv.hex()}")

    # 2. Encrypt message using AES-GCM
    logger.info("Encrypting message payload using AES-128 GCM (Galois/Counter Mode)...")
    cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(message.encode('utf-8')) + encryptor.finalize()
    tag = encryptor.tag
    logger.info(f"Ciphertext generated. Size: {len(ciphertext)} bytes")
    logger.info(f"Authentication Tag generated: {tag.hex()}")

    # 3. Encrypt AES key with RSA Public Key
    logger.info("Wrapping AES Key with Bob's RSA-2048 Public Key (OAEP Padding)...")
    encrypted_aes_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    logger.info("AES Key safely encapsulated into RSA Ciphertext payload.")

    logger.info("========== ENCRYPTION COMPLETE: RETURNING BASE64 BUNDLE ==========\n")
    # 4. Return Base64 encoded values + Raw values for Visualizer transparency
    return {
        "encrypted_key": base64.b64encode(encrypted_aes_key).decode('utf-8'),
        "iv": base64.b64encode(iv).decode('utf-8'),
        "tag": base64.b64encode(tag).decode('utf-8'),
        "ciphertext": base64.b64encode(ciphertext).decode('utf-8'),
        "debug_aes_key": aes_key.hex(),
        "debug_iv": iv.hex(),
        "debug_tag": tag.hex()
    }

def decrypt_message(encrypted_key_b64, iv_b64, tag_b64, ciphertext_b64):
    try:
        logger.info("\n========== STARTING HYBRID DECRYPTION BOB ==========")
        # 1. Decode Base64 values
        logger.info("Decoding Transmitted Base64 Crypto Bundle...")
        encrypted_aes_key = base64.b64decode(encrypted_key_b64)
        iv = base64.b64decode(iv_b64)
        tag = base64.b64decode(tag_b64)
        ciphertext = base64.b64decode(ciphertext_b64)

        # 2. Decrypt AES key using RSA Private Key
        logger.info("Unwrapping AES Key using Bob's RSA-2048 Private Key...")
        aes_key = private_key.decrypt(
            encrypted_aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        logger.info("AES Key successfully recovered and verified intact.")

        # 3. Decrypt message using AES-GCM
        logger.info("Decrypting Ciphertext using recovered AES Key (AES-128 GCM)...")
        cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv, tag), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted_message = decryptor.update(ciphertext) + decryptor.finalize()
        logger.info("Ciphertext successfully decrypted and Authentication Tag strictly verified.")

        logger.info("========== DECRYPTION COMPLETE ==========\n")
        return {
            "message": decrypted_message.decode('utf-8'),
            "debug_recovered_key": aes_key.hex()
        }
    except Exception as e:
        logger.error(f"FATAL: Decryption pipeline failed: {str(e)}")
        raise ValueError(f"Decryption failed: {str(e)}")
