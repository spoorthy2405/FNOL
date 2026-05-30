"""
Prompt Manager — Simple dict-based prompt template registry.

Stores versioned prompt templates for all agents.
Tracks usage for Arize tracing integration.
Uses Python str.format_map() for template rendering — NO Jinja2.
"""

from datetime import datetime


class PromptManager:
    """
    Simple dict-based prompt manager.
    Stores versioned prompt templates for all agents.
    Tracks usage for Arize tracing integration.
    """

    def __init__(self):
        self._templates = {}   # {agent: {template_name: {version: template_str}}}
        self._usage_log = []   # For Arize tracing

    def register(self, agent: str, name: str, version: str, template: str):
        """Register a prompt template."""
        self._templates.setdefault(agent, {}).setdefault(name, {})[version] = template

    def get_prompt(self, agent: str, name: str, variables: dict = None, version: str = "latest") -> str:
        """Render a prompt template with variables."""
        agent_templates = self._templates.get(agent, {})
        template_versions = agent_templates.get(name, {})
        if version == "latest":
            version = sorted(template_versions.keys())[-1] if template_versions else "v1"
        template_str = template_versions.get(version, "")
        rendered = template_str.format_map(variables or {})
        self._usage_log.append({
            "agent": agent, "template": name,
            "version": version, "timestamp": datetime.utcnow().isoformat()
        })
        return rendered

    def list_templates(self, agent: str = None) -> dict:
        """List all registered templates, optionally filtered by agent."""
        if agent:
            return {agent: {name: list(versions.keys())
                for name, versions in self._templates.get(agent, {}).items()}}
        return {a: {name: list(vers.keys()) for name, vers in templates.items()}
            for a, templates in self._templates.items()}

    def get_usage_log(self) -> list:
        """Return the usage log for Arize tracing."""
        return self._usage_log


# Global instance used by all agents
prompt_manager = PromptManager()
