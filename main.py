import os
from argparse import ArgumentParser
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function
from config import MAX_AGENT_LOOPS


def get_api_usage(content_req):
    if content_req.usage_metadata is None:
        raise RuntimeError("failed api request")
    request_tokens = content_req.usage_metadata.prompt_token_count
    response_tokens = content_req.usage_metadata.candidates_token_count
    return request_tokens, response_tokens


def ai_content_req(client, messages):
    content_req = client.models.generate_content(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
        contents=messages,
    )
    return content_req


def run_ai_loop(client, usr_prompt, verbose=False):
    messages = [types.Content(role="user", parts=[types.Part(text=usr_prompt)])]
    return_str = ""
    total_req_tokens_used = 0
    total_resp_tokens_used = 0
    for _ in range(MAX_AGENT_LOOPS):
        content_req = ai_content_req(client, messages)
        if content_req.candidates:
            for candidate in content_req.candidates:
                messages.append(candidate.content)
        else:
            raise Exception("ERROR: No content_req.candidates")

        req_tokens_used, resp_tokens_used = get_api_usage(content_req)
        total_req_tokens_used += req_tokens_used
        total_req_tokens_used += resp_tokens_used
        function_results = []
        function_calls = content_req.function_calls
        if function_calls:
            for function_call in function_calls:
                call_return = call_function(function_call, verbose)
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
                if verbose:
                    print(f"-  {call_return.parts[0].function_response.response}")

                function_results += call_return.parts

            messages.append(types.Content(role="user", parts=function_results))

        else:
            text_parts = [
                part.text
                for part in content_req.candidates[0].content.parts
                if part.text
            ]
            full_text = "\n".join(text_parts)
            return_str += f"{full_text}"
            break

    return return_str, total_req_tokens_used, total_resp_tokens_used


def main():
    parser = ArgumentParser(description="bootdev ai-agent")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    print("Hello from ai-agent!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    ai_content, total_req_tokens_used, total_resp_tokens_used = run_ai_loop(
        client, args.user_prompt, verbose=args.verbose
    )
    if args.verbose:
        print(
            f"User prompt: {args.user_prompt}\nPrompt tokens: {total_req_tokens_used}\nRequest tokens: {total_resp_tokens_used}"
        )

    print(ai_content)


if __name__ == "__main__":
    main()
