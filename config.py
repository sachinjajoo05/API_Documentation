from ontology_pipeline.core.config import AzureLLMConfig


def get_llm_config() -> AzureLLMConfig:
    return AzureLLMConfig.from_env()
