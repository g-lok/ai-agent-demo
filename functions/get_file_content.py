import os
from google.genai import types
from config import *

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read from a file in a specified path relative to the working directory. Filepath must be a valid existing file. Will return either a 10000 character limit of the plaintext file content, or an Error: string",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to file file to read from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path):
    try:
        abs_wd_path = os.path.abspath(working_directory)
        target_file_path = os.path.join(abs_wd_path, file_path)
        target_path = os.path.abspath(os.path.normpath(target_file_path))
        if not os.path.isfile(target_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        valid_target_file = (
            os.path.commonpath([abs_wd_path, target_path]) == abs_wd_path
        )
        if not valid_target_file:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        else:
            with open(target_path, "r") as f:
                contents = f.read(MAX_CHARS)
                if f.read(1):
                    contents += (
                        f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                    )
            return contents

    except Exception as e:
        return f"Error: {e}"
