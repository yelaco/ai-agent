import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import (
    ChatCompletionMessageParam,
)

from call_function import available_functions, call_function
from prompts import system_prompt


def main():
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("api key missing")

    client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=api_key,
    )

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    agent_loop(client, system_prompt, args.user_prompt, args.verbose)


def agent_loop(
    client: OpenAI, system_prompt: str, user_prompt: str, verbose: bool
) -> None:
    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    for _ in range(20):
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            tools=available_functions,
        )

        if not response.usage:
            raise RuntimeError("completion usage unavailable")

        if verbose:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

        message = response.choices[0].message
        messages.append(message)
        if not message.tool_calls:
            print(f"Response:\n{response.choices[0].message.content}")
            break

        for tool_call in message.tool_calls:
            if tool_call.type != "function":
                continue
            result_message = call_function(tool_call, verbose)
            if not result_message["content"]:
                raise RuntimeError("tool call result unavailable")
            print(f"-> {result_message['content']}")
            messages.append(result_message)
    else:
        print("Couldn't finish with current loop limit")
        sys.exit(1)


if __name__ == "__main__":
    main()
