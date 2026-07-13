import re


def extract_bmr_ocr_fields(text):

    data = {}

    field_patterns = {

        "Material Code":
        r"Material Code\s+([0-9]+)",

        "Product Code":
        r"Product Code.*?\|\s*([A-Z]{2}\d+)",

        "Batch No":
        r"Batch No\.\s+([A-Z0-9]+)",

        "Manufacturing Date":
        r"Manufacturing Date\s+([0-9.]+)",

        "Expiry Date":
        r"Expiry Date\s+([0-9.]+)",

        "Metric Size":
        r"Metric Size\s+([0-9]+)",

        "Length":
        r"Suture Length\s+(\d{2,3})",

        "EAN1":
        r"EAN1\s+([0-9]+)",

        "EAN2":
        r"EAN2\s+([0-9]+)",

        "Family":
        r"Family\s+([A-Z0-9]+)",

        "Generic Name":
        r"Generic Name\s+([A-Za-z ]+)"
    }

    for field, pattern in field_patterns.items():

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        if match:

            value = match.group(1).strip()

        if field == "Length" and value == "700":
            value = "70"

        data[field] = value

    return data