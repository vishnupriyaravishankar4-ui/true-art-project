import re

def parse_barcode(raw_barcode):

    parsed_data = {
        "gtin": "",
        "expiry": "",
        "token": ""
    }

    if not raw_barcode:
        return parsed_data

    try:

        # GS1 pattern:
        # (01) GTIN
        # (17) Expiry
        # (21) Serial/Token

        gtin_match = re.search(
            r"\(01\)(\d+)",
            raw_barcode
        )

        expiry_match = re.search(
            r"\(17\)(\d+)",
            raw_barcode
        )

        token_match = re.search(
            r"\(21\)([A-Za-z0-9]+)",
            raw_barcode
        )

        if gtin_match:
            parsed_data["gtin"] = gtin_match.group(1)

        if expiry_match:
            parsed_data["expiry"] = expiry_match.group(1)

        if token_match:
            parsed_data["token"] = token_match.group(1)

    except Exception as e:

        print("Parser Error:", e)

    return parsed_data