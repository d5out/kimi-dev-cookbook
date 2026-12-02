"""Long-context Q&A with clause citations - no vector database needed.

Kimi models have large context windows, so a whole policy can go in the prompt.
Numbering the paragraphs lets the model cite them and lets you check every claim.
"""
import pathlib
import sys

import _path  # noqa: F401
from kimi_cookbook import get_model, make_client

path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (
    pathlib.Path(__file__).parent.parent / "samples" / "clinic_data_policy.md"
)
question = sys.argv[2] if len(sys.argv) > 2 else (
    "Can we send anonymised embryo images to an overseas AI vendor? What conditions apply?"
)

paras = [p.strip() for p in path.read_text().split("\n\n") if p.strip()]
numbered = "\n\n".join(f"[P{i}] {p}" for i, p in enumerate(paras, 1))

resp = make_client().chat.completions.create(
    model=get_model(),
    messages=[
        {"role": "system", "content": (
            "Answer only from the document. Cite paragraph ids like [P3] after every claim. "
            "If the document does not answer the question, say so."
        )},
        {"role": "user", "content": f"<document>\n{numbered}\n</document>\n\nQuestion: {question}"},
    ],
)
print(resp.choices[0].message.content)
