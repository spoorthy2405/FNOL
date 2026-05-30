import os
from arize.otel import register

def init_arize_tracing(project_name="auto-fleet-claims-fnol"):
    """Initialize Arize OpenTelemetry tracing."""

    # Load Arize variables from environment
    space_id = os.getenv("ARIZE_SPACE_ID", "your-space-id")
    api_key = os.getenv("ARIZE_API_KEY", "your-api-key")

    # Set model_id in resource attributes to satisfy Arize backend requirements
    current_attributes = os.environ.get("OTEL_RESOURCE_ATTRIBUTES", "")
    new_attribute = f"model_id={project_name}"
    os.environ["OTEL_RESOURCE_ATTRIBUTES"] = f"{current_attributes},{new_attribute}" if current_attributes else new_attribute

    # Register OpenTelemetry with Arize
    register(
        space_id=space_id,
        api_key=api_key,
        project_name=project_name
    )

    print(f"Arize tracing for '{project_name}' initialized successfully.")
