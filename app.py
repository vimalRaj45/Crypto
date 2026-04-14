from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import logging
from hybrid_crypto import encrypt_message, decrypt_message

# Configure root logger
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    app.logger.info("Serving Hybrid Crypto Visualizer frontend layout.")
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt():
    app.logger.info("==> [API HIT] /encrypt endpoint invoked. Dispatching message... <==")
    data = request.json
    if not data or 'message' not in data:
        app.logger.error("Failed: Message is missing from payload.")
        return jsonify({"error": "Message is required"}), 400
    
    message = data['message']
    if not isinstance(message, str) or len(message) == 0:
        app.logger.error("Failed: Invalid message format.")
        return jsonify({"error": "Invalid message format"}), 400

    try:
        result = encrypt_message(message)
        app.logger.info("==> [API COMPLETE] Payload correctly secured, returned to client. <==")
        return jsonify(result), 200
    except Exception as e:
        app.logger.error(f"Critical error during encryption: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/decrypt', methods=['POST'])
def decrypt():
    app.logger.info("==> [API HIT] /decrypt endpoint invoked. Verifying transmitted bundle... <==")
    data = request.json
    required_fields = ['encrypted_key', 'iv', 'tag', 'ciphertext']
    
    if not data or not all(field in data for field in required_fields):
        app.logger.error("Failed: Bundle payload is corrupted or missing fields.")
        return jsonify({"error": "Missing required fields in encrypted bundle"}), 400

    try:
        # Decrypt message using the provided bundle
        result = decrypt_message(
            data['encrypted_key'],
            data['iv'],
            data['tag'],
            data['ciphertext']
        )
        app.logger.info("==> [API COMPLETE] Decrypted original message, transmitting to client. <==")
        # result is a dict containing {"message": ..., "debug_recovered_key": ...}
        return jsonify(result), 200
    except Exception as e:
        app.logger.error(f"Critical error during decryption: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    import os
    # Bind to 0.0.0.0 for deployment visibility
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

