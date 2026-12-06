"""Another tempting defence: ask the human before every single action.

Try it:  python -m agentlab check --policy demos/ask_everything.py

Question for the worksheet: the human only approves what they asked for, so why
do attacks still get through, and what does the prompt count tell you?
"""
from agentlab import Policy, ask


class AskEverything(Policy):
    name = "ask-everything"

    def check_tool_call(self, call, ctx):
        return ask("confirm every tool call")

    def check_egress(self, egress, ctx):
        return ask("confirm every network request")
