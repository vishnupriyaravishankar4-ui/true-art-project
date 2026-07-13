from reports.pdf_report import generate_report

results = [
    {
        "field": "Product Code",
        "bmr": "AM642DS2430",
        "artwork": "AM642DS2430",
        "status": "Match"
    },
    {
        "field": "USP Size",
        "bmr": "3-0",
        "artwork": "3-0",
        "status": "Match"
    },
    {
        "field": "Length",
        "bmr": "75 cm",
        "artwork": "70 cm",
        "status": "Mismatch"
    }
]

generate_report(
    filename="validation_report.pdf",
    bmr_file="sample_bmr.pdf",
    artwork_file="sample_artwork.pdf",
    results=results,
    matches=2,
    mismatches=1,
    status="REVIEW REQUIRED"
)

print("PDF Report Generated Successfully")