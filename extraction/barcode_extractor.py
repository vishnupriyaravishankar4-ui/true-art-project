from pyzbar.pyzbar import decode
from PIL import Image

def extract_barcode(image_path):

    try:

        image = Image.open(image_path)

        barcodes = decode(image)

        print("Number of barcodes found:", len(barcodes))

        for barcode in barcodes:

            print("Type:", barcode.type)
            print("Data:", barcode.data)

        if not barcodes:
            return None

        return barcodes[0].data.decode("utf-8")

    except Exception as e:

        print("Barcode Error:", e)

        return None