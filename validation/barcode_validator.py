def validate_barcode(bmr_data, barcode_data):

    results = {}

    fields = [
        "gtin",
        "expiry",
        "token"
    ]

    for field in fields:

        bmr_value = str(
            bmr_data.get(field, "")
        ).strip()

        barcode_value = str(
            barcode_data.get(field, "")
        ).strip()

        if bmr_value == barcode_value:

            results[field] = {
                "status": "MATCH",
                "bmr": bmr_value,
                "barcode": barcode_value
            }

        else:

            results[field] = {
                "status": "MISMATCH",
                "bmr": bmr_value,
                "barcode": barcode_value
            }

    return results