import os
import subprocess
from google import genai
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
            name="run_python_file",
            description="Runs a given file_path as long as it is a python file, it can be called with args too that are optional and default to None",
            parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                            "file_path": types.Schema(
                                    type=types.Type.STRING,
                                    description="File path of the python file you want to run"
                                ),
                            "args": types.Schema(
                                    type=types.Type.ARRAY,
                                    description="Optional list of arguments to pass to the script",
                                    items=types.Schema(
                                            type=types.Type.STRING,
                                            description="Single argument string",
                                        ),
                                ),
                        },
                    required=["file_path"],
                    ),
        )

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_path = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
        if not valid_target_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        is_file = os.path.isfile(target_path)
        if not is_file:
            return f'Error: "{file_path}" does not exist or is not a regular file'

        isPython = file_path.endswith(".py")
        if not isPython:
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_path]
        if args != None:
            command.extend(args)

        final = [];

        completed = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)

        if completed.returncode != 0:
            final.append(f"Process exited with code {complete.returncode}")
        if not completed.stdout and not completed.stderr:
            final.append(f"No output produced")
        if completed.stdout:
            final.append(f"STDOUT:\n{completed.stdout}")
        if completed.stderr:
            final.append(f"STDERR:\n{completed.stderr}")
        return "\n".join(final)

    except Exception as e:
        return f"Error: executing Python file: {e}"
