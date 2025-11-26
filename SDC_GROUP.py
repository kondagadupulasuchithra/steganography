from PIL import Image

def _to_bitlist(data: bytes) -> list:
    bits = []
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits

def _from_bitlist(bits: list) -> bytes:
    out = bytearray()
    for i in range(0, len(bits), 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | bits[i + j]
        out.append(byte)
    return bytes(out)

def hide_text_in_image(input_path, output_path, message):
    img = Image.open(input_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')

    message_bytes = message.encode('utf-8')
    header = len(message_bytes).to_bytes(4, 'big')
    payload = header + message_bytes
    payload_bits = _to_bitlist(payload)

    pixels = list(img.getdata())
    flat = [c for px in pixels for c in px]

    if len(payload_bits) > len(flat):
        print("❌ Message too large for this image!")
        return

    for i, bit in enumerate(payload_bits):
        flat[i] = (flat[i] & ~1) | bit

    new_pixels = [tuple(flat[i:i+3]) for i in range(0, len(flat), 3)]
    stego = Image.new('RGB', img.size)
    stego.putdata(new_pixels)
    stego.save(output_path, 'PNG')
    print(f"✅ Message hidden successfully in {output_path}")

def reveal_text_from_image(path):
    img = Image.open(path)
    if img.mode != 'RGB':
        img = img.convert('RGB')

    pixels = list(img.getdata())
    flat = [c for px in pixels for c in px]

    header_bits = [flat[i] & 1 for i in range(32)]
    header_bytes = _from_bitlist(header_bits)
    msg_len = int.from_bytes(header_bytes, 'big')

    message_bits = [flat[i] & 1 for i in range(32, 32 + msg_len * 8)]
    message_bytes = _from_bitlist(message_bits)
    message = message_bytes.decode('utf-8')

    print("🕵 Hidden message is:")
    print(message)

def main():
    print("====== Steganography Tool ======")
    print("1. Hide a message in image")
    print("2. Reveal message from image")
    choice = input("Enter your choice (1/2): ")

    if choice == '1':
        input_img = input("Enter input image name (with extension): ")
        output_img = input("Enter output image name (to save): ")
        message = input("Enter the message to hide: ")
        hide_text_in_image(input_img, output_img, message)

    elif choice == '2':
        input_img = input("Enter stego image name (with extension): ")
        reveal_text_from_image(input_img)

    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()
