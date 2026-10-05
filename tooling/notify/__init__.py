"""Omniverso notification layer.

Public surface:

    from tooling.notify.events import build_event, format_message
    from tooling.notify.bus import Bus
    from tooling.notify.adapters.console import ConsoleAdapter
    from tooling.notify.adapters.telegram import TelegramAdapter
    from tooling.notify.notify import emit

`notify.emit(event, adapters=(...))` is the one function every emitter
(hooks, harness, build scripts) calls.
"""
