import csv
import io
from typing import Iterable


def build_predictions_csv(rows: Iterable[dict]) -> str:
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=[
            "input_text",
            "cleaned_text",
            "predicted_label",
            "spam_probability",
            "ham_probability",
            "confidence_band",
            "language_hint",
            "created_at",
        ],
    )
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return output.getvalue()