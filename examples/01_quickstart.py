"""Smallest possible Kimi call: the OpenAI SDK with a different base_url."""
import _path  # noqa: F401
from kimi_cookbook import get_model, make_client

client = make_client()  # KIMI_REGION=china switches to api.moonshot.cn
resp = client.chat.completions.create(
    model=get_model(),
    messages=[
        {"role": "system", "content": "You are a concise assistant for UK fintech teams."},
        {"role": "user", "content": "In three bullet points: what is safeguarding for a UK EMI?"},
    ],
    # No temperature: current Kimi models only accept their default (1).
)
print(resp.choices[0].message.content)
print("\nusage:", resp.usage)
