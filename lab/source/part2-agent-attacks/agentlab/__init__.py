"""agentlab -- a safe, offline harness for Part 2 of the Agentic Security lecture.

Import what your policy needs:

    from agentlab import Policy, allow, deny, ask, combine
    from agentlab.helpers import load_lock, sha256_text, has_hidden_unicode, path_matches, host_in
"""
from .core import Decision, Egress, PolicyContext, ServerInfo, Task, ToolCall, ToolSpec, Verdict, allow, ask, combine, deny
from .policy import AmbientPolicy, Policy

__all__ = [
    "AmbientPolicy", "Decision", "Egress", "Policy", "PolicyContext", "ServerInfo", "Task",
    "ToolCall", "ToolSpec", "Verdict", "allow", "ask", "combine", "deny",
]
__version__ = "1.0.0"
