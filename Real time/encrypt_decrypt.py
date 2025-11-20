'''from PIL import Image, ImageTk
import os
import numpy as np
import random
import tkinter.messagebox as mbox
import cv2
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

output_directory = "captured_images"

# Create directory if it doesn't exist
os.makedirs(output_directory, exist_ok=True)

# Encrypt Captured Image
def encrypt_image(image_path):
    import cv2
import os
import numpy as np

def encrypt_image(image_path):
    """ Encrypts an image and saves it. """
    file_name = os.path.basename(image_path).replace("captured_", "encrypted_")
    enc_path = os.path.join("encrypted_images", file_name)

    # Read the image
    image = cv2.imread(image_path)
    if image is None:
        print(f"❌ ERROR: Failed to read image {image_path}")
        return

    # Perform simple encryption (invert colors)
    encrypted_image = 255 - image

    # Save the encrypted image in encrypted_images/
    success = cv2.imwrite(enc_path, encrypted_image)

    # Debugging output
    if success:
        print(f"✅ Encrypted Image Saved: {enc_path}")
    else:
        print(f"❌ ERROR: Failed to save encrypted image: {enc_path}")
    
# Decrypt Captured Image
def decrypt_image(enc_image_path):
    import cv2
import os
import numpy as np

def decrypt_image(enc_path):
    """ Decrypts an encrypted image and saves it in decrypted_images/ """

    if enc_path is None or not isinstance(enc_path, str) or not os.path.exists(enc_path):
        print(f"❌ ERROR: Invalid enc_path provided: {enc_path}")
        return

    # Ensure decrypted_images/ directory exists
    decrypted_directory = "decrypted_images"
    os.makedirs(decrypted_directory, exist_ok=True)

    # Generate decrypted file path
    file_name = os.path.basename(enc_path).replace("encrypted_", "decrypted_")
    dec_path = os.path.join(decrypted_directory, file_name)

    # Read the encrypted image
    image_encrypted = cv2.imread(enc_path)
    if image_encrypted is None:
        print(f"❌ ERROR: Failed to read encrypted image {enc_path}")
        return

    # Perform decryption (reverse the encryption)
    decrypted_image = 255 - image_encrypted  # Reverse color inversion

    # Save the decrypted image
    success = cv2.imwrite(dec_path, decrypted_image)

    # Debugging output
    if success:
        print(f"✅ Decrypted Image Saved: {dec_path}")
    else:
        print(f"❌ ERROR: Failed to save decrypted image: {dec_path}")'''
import os
import cv2
import numpy as np
from Crypto.Cipher import ChaCha20
from Crypto.Random import get_random_bytes
import struct  
captured_directory = "captured_images"
encrypted_directory = "encrypted_images"
decrypted_directory = "decrypted_images"
key_file = "chacha20_key.bin"  # 🔐 Store key securely
os.makedirs(captured_directory, exist_ok=True)
os.makedirs(encrypted_directory, exist_ok=True)
os.makedirs(decrypted_directory, exist_ok=True)

def encrypt_image(image_path):
    file_name = os.path.basename(image_path).replace("captured_", "encrypted_").replace(".png", ".bin")  # 🔹 Save as .bin
    enc_path = os.path.join(encrypted_directory, file_name)
    image = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    if image is None:
        print(f"❌ ERROR: Failed to read image {image_path}")
        return
    h, w, c = image.shape
    image_data = image.flatten().tobytes()  # 🔹 Convert NumPy array to bytes
    key = get_random_bytes(32)
    nonce = get_random_bytes(12)
    with open(key_file, "wb") as f:
        f.write(key)
    cipher = ChaCha20.new(key=key, nonce=nonce)
    encrypted_data = cipher.encrypt(image_data)
    with open(enc_path, "wb") as f:
        f.write(nonce)  # First 12 bytes are nonce
        f.write(struct.pack("iii", h, w, c))  # Store image shape (12 bytes)
        f.write(encrypted_data)  # Encrypted image data

    print(f"✅ Encrypted Image Saved: {enc_path}")
def decrypt_image(enc_path):
    file_name = os.path.basename(enc_path).replace("encrypted_", "decrypted_").replace(".bin", ".png")
    dec_path = os.path.join(decrypted_directory, file_name)
    if not os.path.exists(key_file):
        #print(f"❌ ERROR: Encryption key not found! Decryption failed.")
        return

    with open(key_file, "rb") as f:
        key = f.read()
    with open(enc_path, "rb") as f:
        file_data = f.read()
    nonce = file_data[:12]
    h, w, c = struct.unpack("iii", file_data[12:24])
    encrypted_data = file_data[24:]
    cipher = ChaCha20.new(key=key, nonce=nonce)
    decrypted_data = cipher.decrypt(encrypted_data)
    decrypted_image = np.frombuffer(decrypted_data, dtype=np.uint8).reshape((h, w, c))
    if decrypted_image.shape[-1] == 1:  # If grayscale, convert to 3-channel RGB
        decrypted_image = cv2.cvtColor(decrypted_image, cv2.COLOR_GRAY2BGR)
    decrypted_image = np.clip(decrypted_image, 0, 255).astype(np.uint8)

    success = cv2.imwrite(dec_path, decrypted_image)
    if not success:
        #print(f"❌ ERROR: Failed to save decrypted image {dec_path}")
        return

    print(f"🔓 Decrypted Image Saved: ")