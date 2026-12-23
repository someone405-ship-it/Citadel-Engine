# Citadel Engine compatibility shim — re-exports citadel_kit
from citadel_kit import *  # noqa: F401,F403
try:
    from citadel_kit import toolkit_data, memory_api, audit_gates, genre_guides
except ImportError:
    pass
