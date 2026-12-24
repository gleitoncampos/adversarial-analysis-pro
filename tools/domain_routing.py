"""Resolve an explicit invocation or a caller's domain inference."""
MODULES = {
    "architecture": "architecture",
    "code": "code",
    "decision": "decision",
    "product": "product",
    "research": "research",
    "hypothesis": "research",
    "review": "general",
}


def route_domain(mode=None, *, inferred=None):
    if mode is not None and mode not in MODULES:
        raise ValueError(f"Unknown invocation mode: {mode}")
    if inferred is not None and inferred not in MODULES.values():
        raise ValueError(f"Unknown inferred domain: {inferred}")
    if mode in (None, "review") and inferred:
        return f"references/domains/{inferred}.md"
    return f"references/domains/{MODULES.get(mode, 'general')}.md"
