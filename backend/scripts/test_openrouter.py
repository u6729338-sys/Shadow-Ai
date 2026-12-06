
import asyncio
import sys

from app.providers.openai_compatible import (
    AIProviderError,
    generate_response,
)


async def main():
    try:
        await generate_response(
            [
                {
                    "role": "user",
                    "content": "Reply with the single word: CONNECTED",
                }
            ]
        )
        print("SUCCESS: SHADOW connected to the configured AI provider.")
        return 0

    except AIProviderError as exc:
        print(f"CONNECTION FAILED: {exc}")
        return 1

    except Exception:
        print("CONNECTION FAILED: An unexpected error occurred.")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
