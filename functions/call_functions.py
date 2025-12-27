from google import genai
from google.genai import types
from functions.get_files_info import get_files_info
from functions.get_files_content import get_file_content
from functions.run_python_file import run_python_file
from functions.write_files import write_file

def call_function(function_call, verbose=False):
    if verbose == True:
        print(f"Calling function: {function_call.name}({functon_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")

    # Making a dictionary of the available functions
    function_map = {
        "get_file_content": get_file_content,
        "get_files_info": get_files_info,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    function_name = function_call.name or ""

    if function_name not in function_map:
        return types.Content(
                    role="tool",
                    parts=[
                        types.Part.from_function_response(
                            name=function_name,
                            response={"error": f"Unkown function: {function_name}"}
                        )
                    ],
                )
    else:
        args = dict(function_call.args) if function_call.args else {}
        args["working_directory"] = "./calculator"

        # Call function and store result
        function_result = function_map[function_name](**args)

        return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_name,
                        response={"result": function_result},
                    )
                ],
        )


