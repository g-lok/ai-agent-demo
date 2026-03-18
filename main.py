import os
from argparse import ArgumentParser
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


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
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
        contents=messages,
    )
    req_tokens_used, resp_tokens_used = get_api_usage(content_req)
    function_calls = content_req.function_calls

    return_str = ""
    function_results = []
    if args.verbose:
        verbose_msg = f"User prompt: {args.user_prompt}\nPrompt tokens: {req_tokens_used}\nResponse tokens: {resp_tokens_used}\n"
        return_str += verbose_msg
    if function_calls:
        for function_call in function_calls:
            call_return = call_function(function_call, args.verbose)
            if not call_return.parts:
                raise Exception(
                    f"ERROR: functional call {function_call.name}({function_call.args}) returned no .parts"
                )
            if not call_return.parts[0].function_response:
                raise Exception(
                    "ERROR: function call {function_call.name}({function_call.args}) returned no function_response"
                )
            if not call_return.parts[0].function_response.response:
                raise Exception(
                    "ERROR: function call {function_call.name}({function_call.args}) returned no response"
                )

            function_results += call_return.parts[0]
            if args.verbose:
                print(f"-> {call_return.parts[0].function_response.response}")

    # text_parts = [
    #     part.text for part in content_req.candidates[0].content.parts if part.text
    # ]
    # full_text = "\n".join(text_parts)
    #
    # return_str += f"{full_text}"
    #
    # print(return_str)


if __name__ == "__main__":
    main()
