import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.planner import Planner


class DummyLLM:
    def __init__(self, payload):
        self.payload = payload

    def call(self, prompt, system_prompt=None, json_mode=False, temperature=0.7):
        return self.payload

    def parse_json(self, response):
        return {"document_type": "Business Proposal", "assumptions": ["Retail HR chatbot"], "task_specs": [{"name": "Objectives", "reason": "Define the goal"}]}


def test_planner_accepts_plain_text_json_with_markdown():
    planner = Planner(DummyLLM('```json\n{"document_type": "Business Proposal", "assumptions": ["Retail HR chatbot"], "task_specs": [{"name": "Objectives", "reason": "Define the goal"}]}\n```'))
    plan = planner.plan("Create a proposal")
    assert plan.document_type == "Business Proposal"
    assert len(plan.tasks) == 1
