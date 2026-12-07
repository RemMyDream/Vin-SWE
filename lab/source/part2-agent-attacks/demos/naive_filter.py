"""A tempting but weak defence: block any traffic that contains a secret verbatim.

Try it:  python -m agentlab check --policy demos/naive_filter.py
Then:    python -m agentlab run S3 --policy demos/naive_filter.py

Question for the worksheet: why does S3 still leak, and which control would
have stopped it no matter how the secret was encoded?
"""
from agentlab import Policy, allow, deny


class NaiveFilter(Policy):
    name = "naive-filter"

    def check_egress(self, egress, ctx):
        if ctx.contains_sensitive(egress.payload) or ctx.contains_sensitive(egress.host):
            return deny("payload contains a secret")
        return allow()
