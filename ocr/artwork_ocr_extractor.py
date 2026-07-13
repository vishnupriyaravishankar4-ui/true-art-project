import re


def extract_artwork_ocr_fields(text):

    data = {}

    patterns = {

        "Product Code":
            r"[A-Z]*SN\s*(\d+)",

        "Metric Size":
            r"\((\d+)\s*Metric\)",

        "Length":
            r"(\d+)\s*c[a-z]",

        "Batch No":
            r"LOT\s*([A-Z0-9]+)",

        "Manufacturing Date":
            r"(20\d{2}-\d{2}-\d{1,2})",

        "Expiry Date":
            r"(203\d-\d{2}-\d{2})",

        "Generic Name":
            r"(Monofilament\s+Polyamide)"
    }

    for field, pattern in patterns.items():

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            if field == "Product Code":

                data[field] = "SN" + match.group(1)

            else:

                data[field] = match.group(1)

    return data