from dotenv import dotenv_values
import requests


def check_chat_model(base_url: str, api_key: str, model: str) -> bool:
    response = requests.post(
        f"{base_url.rstrip('/')}/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [{"role": "user", "content": "Please reply with OK only."}],
            "temperature": 0,
            "max_tokens": 8,
            "extra_body": {"enable_thinking": False},
        },
        timeout=30,
    )
    if response.ok:
        print(f"{model}: OK")
        return True
    print(f"{model}: FAIL {response.status_code} {response.text[:180]}")
    return False


def main() -> int:
    env = dotenv_values(".env")
    api_key = env.get("OPENAI_API_KEY")
    base_url = env.get("OPENAI_BASE_URL")
    models = [env.get("LLM_DEFAULT_MODEL"), env.get("VL_MODEL")]

    if not api_key or not base_url:
        print("OPENAI_API_KEY or OPENAI_BASE_URL is missing.")
        return 1

    ok = True
    for model in [m for m in models if m]:
        ok = check_chat_model(base_url, api_key, model) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
