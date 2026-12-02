"""List the models your key can use, so you can set KIMI_MODEL."""
import _path  # noqa: F401
from kimi_cookbook import make_client, resolve_base_url

client = make_client()
print(f"Endpoint: {resolve_base_url()}")
for m in sorted(client.models.list().data, key=lambda m: m.id):
    print(" -", m.id)
