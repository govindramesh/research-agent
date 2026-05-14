from research_agent.services.inference import InferenceConfig


def test_inference_config_defaults_to_llama31_server() -> None:
    config = InferenceConfig()

    assert config.base_url == "http://127.0.0.1:8080/v1"
    assert config.model == "mlx-community/Meta-Llama-3.1-8B-Instruct-4bit"
