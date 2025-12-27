import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.get_files_info import schema_get_files_info
from functions.get_files_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_files import schema_write_file
from functions.call_functions import call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    # Raising a Runtime Error if the API key is not in the env variables
    if api_key == None:
        raise RuntimeError('No Api Key Found')

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    # Creating the messages list from all the previous contact
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    # Making a client with the google api key
    client = genai.Client(api_key=api_key)
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")

    for _ in range(20):
        try:
            final_response = generate_content(client, messages, args.verbose, system_prompt)
            if final_response:
                print("Final response:")
                print(final_response)
                return
        except Exception as e:
            print(f"Error in generate_content: {e}")
        

def generate_content(client, messages, verbose, prompt):
    available_functions = types.Tool(
        function_declarations=[schema_get_files_info, 
                               schema_get_file_content,
                               schema_run_python_file,
                               schema_write_file,
                               ],
    )


    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=prompt
            ),
    )
    
    for msg in response.candidates:
        messages.append(msg.content)
    
    usage = response.usage_metadata
    if usage == None:
        raise RuntimeError('Gemini API Response appears to be malformed')
    
    # Print Details if verbose is set to true
    if verbose:
        print(f"Prompt tokens: {usage.prompt_token_count}")
        print(f"Response tokens: {usage.candidates_token_count}")
    # If the model has called any functions it should now print it here
    function_responses = []
    if response.function_calls != None:
        for function_call in response.function_calls:
            function_call_result = call_function(function_call)
            if function_call_result.parts == None or len(function_call_result.parts) == 0:
                raise Exception('No parts in the Function response')
            if function_call_result.parts[0].function_response == None:
                raise Exception('The function response is None')
            if function_call_result.parts[0].function_response.response == None:
                raise Exception('The true response is None')
            function_responses.append(function_call_result.parts[0])
            if verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

    user_messages = types.Content(role="user", parts=function_responses)
    messages.append(user_messages)

    if response.function_calls == None and response.text != None:
        return response.text


if __name__ == "__main__":
    main()
