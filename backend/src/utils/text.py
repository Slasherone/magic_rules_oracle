import re


def strip_thinking(text: str) -> str:
    """Remove<think>...</think> blocks and leading/trailing whitespace."""
    cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    return cleaned.strip()


def is_refusal(text: str) -> bool:
    """Check if the response indicates insufficient evidence / knowledge boundary."""
    refusal_signals = [
        "nao encontrei",
        "não encontrei",
        "insuficientes",
        "informação não encontrada",
        "informacao nao encontrada",
        "escopo deste documento",
    ]
    lower = text.lower()
    return any(signal in lower for signal in refusal_signals)
