from contextvars import ContextVar

session = ContextVar("session", default=None)

def configure(config, connection):
    private = config.get("mode") == "private"
    online = private and config.get("online") is True and bool(config.get("api_key"))
    session.set((connection,config if online else {}))
    return private

def active():
    state=session.get()
    return bool(state and state[1])
