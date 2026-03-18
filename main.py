import os
from argparse import ArgumentParser
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt


def get_api_usage(content_req):
    if content_req.usage_metadata is None:
        raise RuntimeError("failed api request")
    request_tokens = content_req.usage_metadata.prompt_token_count
    response_tokens = content_req.usage_metadata.candidates_token_count
    return request_tokens, response_tokens


def main():
    parser = ArgumentParser(description="bootdev ai-agent")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    print("Hello from ai-agent!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    content_req = client.models.generate_content(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(system_instruction=system_prompt),
        contents=messages,
    )
    req_tokens_used, resp_tokens_used = get_api_usage(content_req)

    if args.verbose:
        verbose_msg = f"User prompt: {args.user_prompt}\nPrompt tokens: {req_tokens_used}\nResponse tokens: {resp_tokens_used}"
        print(verbose_msg)
    else:
        print(content_req.text)


if __name__ == "__main__":
    main()
