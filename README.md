# Hybrid Encryption Web Application: Secure Data Transmission System

## 1. Project Overview
The **Hybrid Encryption Web App** is a secure, production-ready system designed to demonstrate how modern cryptographic techniques protect sensitive data during transmission. It combines the speed of symmetric encryption (AES) with the security of asymmetric encryption (RSA) to provide a robust solution for ensuring data confidentiality, integrity, and authenticity.

## 2. Objectives
- **Secure Key Exchange:** Utilize asymmetric encryption to securely exchange cryptographic keys over an insecure channel.
- **Efficient Data Transmission:** Leverage symmetric encryption for fast and efficient encryption of large payloads.
- **Data Integrity:** Ensure that the transmitted data has not been tampered with during transit using cryptographic authentication tags.
- **Visualization:** Provide a real-time, user-friendly visualizer to demonstrate the multi-step encryption and decryption process.

## 3. Technology Stack
- **Backend Framework:** Python (Flask)
- **Cryptographic Library:** `cryptography` (Python package implementing standard cryptographic primitives)
- **Frontend:** HTML, CSS, JavaScript (Interactive UI with Glassmorphism)
- **Architecture:** REST API endpoints (`/encrypt`, `/decrypt`) facilitating JSON-based communication.

## 4. Cryptographic Algorithms Used
### A. Symmetric Encryption: AES-128-GCM
- **Algorithm:** Advanced Encryption Standard (AES) with 128-bit keys.
- **Mode:** Galois/Counter Mode (GCM).
- **Purpose:** Used to encrypt the actual message/payload. GCM is an authenticated encryption mode, meaning it simultaneously provides both confidentiality and data authenticity (integrity check).

### B. Asymmetric Encryption: RSA-2048
- **Algorithm:** Rivest–Shamir–Adleman (RSA) with 2048-bit key size.
- **Padding:** OAEP (Optimal Asymmetric Encryption Padding) with SHA-256 hash.
- **Purpose:** Used exclusively to encrypt and securely transmit the symmetric AES key. RSA is computationally expensive, making it unsuitable for encrypting large data directly, but perfectly suited for key exchange.

## 5. System Architecture & Workflow

### The Encryption Phase (Alice -> Bob)
1. **AES Key Generation:** A fast 128-bit symmetric AES key and a 96-bit Initialization Vector (IV) are randomly generated.
2. **Payload Encryption:** The original plaintext message is encrypted using AES-128-GCM. This produces the **Ciphertext** and an **Authentication Tag**.
3. **Key Encapsulation:** The symmetric AES key is encrypted using the recipient's (Bob's) RSA-2048 Public Key.
4. **Bundle Creation:** The system packages the Encrypted AES Key, IV, Authentication Tag, and Ciphertext into a single Base64 encoded JSON payload.

### The Decryption Phase (Bob <- Alice)
1. **Key Unwrapping:** The recipient (Bob) uses their RSA-2048 Private Key to securely decrypt and recover the AES key.
2. **Integrity Validation & Decryption:** Using the recovered AES key, IV, and Authentication Tag, the cipher processes the payload. If the tag matches, integrity is verified, and the original plaintext message is safely decrypted.

## 6. Key Features
- **Real-Time Logging:** The backend includes a detailed `logging` pipeline that tracks the operational steps of the crypto engine in real-time, outputting critical milestones to the terminal.
- **Authentication Tag:** By utilizing AES-GCM, the system guarantees that if the ciphertext is altered in transit, the decryption process will immediately fail, protecting against chosen-ciphertext attacks.
- **Modern UI:** The frontend provides a clear, step-by-step visual representation of the payload securing process, making complex cryptographic concepts accessible and easy to understand.
- **Stateless API:** Designed cleanly with RESTful principles, allowing standard JSON payloads for broad integration compatibility.

## 7. Use Cases & Applications
This hybrid architecture mirrors the fundamental principles used in modern secure communications protocols such as:
- **TLS/SSL (HTTPS):** Securing internet traffic.
- **Secure Messaging:** End-to-End Encrypted (E2EE) chat applications (e.g., WhatsApp, Signal).
- **Secure File Storage/Transfer:** Establishing a secure channel before transferring large datasets.

## 8. Conclusion
The Hybrid Encryption Web Application successfully demonstrates a practical, secure implementation of modern cryptography. By dividing responsibilities—using RSA for key exchange and AES for data encryption—the system achieves both maximum security and optimal computational performance, representing industry-standard best practices in software security.
