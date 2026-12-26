"""Per-client VAD settings (socket set_settings, 2026-12-25: one set per microphone): laid over the service's
settings for that client only; {} goes back; bad values refused; never saved."""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile

os.environ["VAD_SETTINGS_PATH"] = os.path.join(tempfile.gettempdir(), "vad_test_session_settings.json")

from engine import VadEngine  # noqa: E402
from settings import get_settings, settings_for  # noqa: E402


async def run() -> None:
    eng = VadEngine()
    base = get_settings()
    res = await eng.set_session_settings("mic-a", {"threshold": 0.7, "min_speech_ms": 300, "bogus": 1})
    assert res["ok"] and res["own"] == ["min_speech_ms", "threshold"], res
    assert settings_for(eng.sessions.get("mic-a").settings_patch).threshold == 0.7
    assert settings_for(eng.sessions.get("mic-b").settings_patch).threshold == base.threshold   # other client
    assert get_settings().threshold == base.threshold                                          # service unchanged
    assert not (await eng.set_session_settings("mic-a", {"threshold": "high"}))["ok"]
    assert (await eng.set_session_settings("mic-a", {}))["settings"]["threshold"] == base.threshold


def main() -> int:
    asyncio.run(run())
    print("OK: per-client settings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
