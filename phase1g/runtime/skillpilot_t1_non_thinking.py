"""Phase 1F-frozen T1 external engine.

This module deliberately mirrors SR-Agents' ``direct`` engine.  Its only
request-semantic change is the DeepSeek payload that explicitly disables
thinking.  It is project-owned and is intended to be loaded with SR-Agents'
``--plugin phase1g.runtime.skillpilot_t1_non_thinking`` mechanism.
"""

from sragents.infer.base import InferenceResult, register_engine
from sragents.infer.engines.tool_loop import run_with_tools
from sragents.llm import chat
from sragents.prompts import build_prompt


@register_engine("skillpilot_t1_non_thinking_direct")
class SkillPilotT1NonThinkingDirectEngine:
    """DirectEngine semantics with only explicit disabled-thinking added."""

    def __init__(self, temperature: float = 0.7, max_tokens: int = 4096):
        self.temperature = temperature
        self.max_tokens = max_tokens

    def run(
        self,
        instance: dict,
        skills: list[dict],
        client,
        model: str,
        **kwargs,
    ) -> InferenceResult:
        skill_texts = [skill["content"] for skill in skills if skill.get("content")]
        system, user = build_prompt(instance, skills=skill_texts)

        # Frozen Phase 1F treatment: the sole intentional request difference.
        extra = {"thinking": {"type": "disabled"}}
        tools = [tool for skill in skills for tool in skill.get("tools", [])]

        if tools:
            model_output, transcript = run_with_tools(
                client,
                model,
                system,
                user,
                tools,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                extra_body=extra,
            )
        else:
            model_output = chat(
                client,
                model,
                user,
                system=system,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                extra_body=extra,
            )
            transcript = None

        return InferenceResult(
            raw_output=model_output,
            transcript=transcript,
            skill_ids_used=[skill["skill_id"] for skill in skills],
        )
