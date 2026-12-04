import io

import qrcode


def make_qr_png(data: str) -> bytes:
    """Generate a QR code PNG image from the given data.

    Args:
        data (str): The data to encode in the QR code.

    Returns:
        bytes: The PNG image data of the generated QR code.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    # Save the image to a bytes buffer
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()
