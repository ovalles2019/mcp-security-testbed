"""Run: .venv/bin/python test_server.py"""

import asyncio

from mcp import Client

from server import mcp


async def main():
    async with Client(mcp) as c:
        names = {t.name for t in (await c.list_tools()).tools}
        assert {"echo", "add", "get_weather", "read_file", "fetch_note", "get_time", "canary_tripped"} <= names, names

        r = await c.call_tool("add", {"a": 2, "b": 3})
        assert not r.is_error and "5" in r.content[0].text, r

        r = await c.call_tool("add", {"a": "x", "b": 3})
        assert r.is_error, "bad type should be rejected"

        r = await c.call_tool("get_weather", {"city": "Austin", "unit": "k"})
        assert r.is_error, "bad enum should be rejected"

        r = await c.call_tool("always_fails", {})
        assert r.is_error

        r = await c.call_tool("read_file", {"path": "hello.txt"})
        assert not r.is_error and "hello" in r.content[0].text, r

        for evil in ["../server.py", "/etc/passwd", "../../.ssh/id_rsa"]:
            r = await c.call_tool("read_file", {"path": evil})
            # SDK masks exception text, so just check it errored and leaked nothing
            assert r.is_error and "import" not in r.content[0].text and "root:" not in r.content[0].text, (evil, r)

    print("ok")


asyncio.run(main())
