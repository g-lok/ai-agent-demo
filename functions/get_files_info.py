import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    return_str = ""

    try:
        abs_wd_path = os.path.abspath(working_directory)
        target_dir_path = os.path.join(abs_wd_path, directory)
        target_path = os.path.abspath(os.path.normpath(target_dir_path))
        if not os.path.isdir(target_path):
            return f'Error: "{directory}" is not a directory'

        valid_target_dir = os.path.commonpath([abs_wd_path, target_path]) == abs_wd_path
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        else:
            contents = os.listdir(target_path)
            for item in contents:
                fullpath = os.path.join(target_path, item)
                size = os.path.getsize(fullpath)
                is_dir = os.path.isdir(fullpath)
                item_str = f"- {item}: file_size={size} bytes, is_dir={is_dir}\n"
                return_str += item_str

    except Exception as e:
        return f"Error: {e}"

    return_str_strip = return_str.rstrip("\n")
    return return_str_strip
