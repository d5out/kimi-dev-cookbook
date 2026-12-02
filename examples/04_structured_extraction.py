"""JSON mode + local schema validation + one self-correcting retry."""
import json
import pathlib

import _path  # noqa: F401
from kimi_cookbook import get_model, make_client
from kimi_cookbook.extract import extract_invoice

doc = (pathlib.Path(__file__).parent.parent / "samples" / "invoice.txt").read_text()
print(json.dumps(extract_invoice(make_client(), get_model(), doc), indent=2))
