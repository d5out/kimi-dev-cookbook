"""Fake OpenAI-style client so tests run offline without a key."""
from types import SimpleNamespace as NS


def text_reply(content):
    return NS(choices=[NS(message=NS(content=content, tool_calls=None))])


def tool_reply(*calls):
    tc = [NS(id=f"call_{i}", function=NS(name=n, arguments=a)) for i, (n, a) in enumerate(calls)]
    return NS(choices=[NS(message=NS(content="", tool_calls=tc))])


class FakeClient:
    def __init__(self, replies):
        self._replies = list(replies)
        self.requests = []
        self.chat = NS(completions=NS(create=self._create))

    def _create(self, **kwargs):
        self.requests.append(kwargs)
        return self._replies.pop(0)
