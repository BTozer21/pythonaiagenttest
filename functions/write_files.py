import os
from google import genai
from google.genai import types

schema_write_file = types.FunctionDeclaration(
            name="write_file",
            description="Creates a file with the specified content",
            parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                            "file_path": types.Schema(
                                    type=types.Type.STRING,
                                    description="File path to display the content from (there is no default value)"
                                ),
                            "content": types.Schema(
                                    type=types.Type.STRING,
                                    description="Content to write into the file"
                                ),
                        },
                    required=["file_path", "content"],
                    ),
        )

def write_file(working_directory, file_path, content):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_path = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
        if not valid_target_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        is_dir = os.path.isdir(target_path)
        if is_dir:
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(target_path), exist_ok=True)

        with open(target_path, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"
