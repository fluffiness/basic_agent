import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt, initial_prompt
from call_function import available_functions, call_function

import warnings
warnings.filterwarnings("ignore")

def get_response(client, model, content, config):
    response = client.models.generate_content(
        model=model, 
        contents=content,
        config=config
    )
    return response

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("API key not found")
    
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    model="gemini-2.5-flash"
    config=types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt,
        # temperature=0,
    )
    client = genai.Client(api_key=api_key)

    user_prompt = args.user_prompt
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    for _ in range(20):
        response = client.models.generate_content(
            model=model, 
            contents=messages,
            config=config,
        )

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if args.verbose:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        if response.function_calls:
            function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=True)
                if not function_call_result.parts:
                    raise Exception("Error: empty types.Content.parts")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("Error: missing FunctionResponse")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Error: empty FunctionResponse")
                function_responses.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_responses))
        if not response.function_calls and response.text:
            print(f"Final response: \n{response.text}")
            break # No more function calls made
    else: # runs if no break was hit, i.e. iteration limit reached
        print("Error: Maximum iteration reached without producing final response.")
        exit(1)


if __name__ == "__main__":
    main()
