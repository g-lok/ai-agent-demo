import os
import subprocess
from typing import Type
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a python script '*.py' with optional arguments in a specified path relative to the working directory. Filepath must be a valid existing file. Will return stdout, stderr, exit status code, or an Error: string",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to file file to read from, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional array of string arguments that will be postfixed to the python scipt execution command",
                items=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "arg": types.Schema(
                            type=types.Type.STRING,
                            description="optional argument to be passed to the python interpreter when executing a python script",
                        ),
                    },
                    required=[],
                ),
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        abs_wd_path = os.path.abspath(working_directory)
        target_file_path = os.path.join(abs_wd_path, file_path)
        target_path = os.path.abspath(os.path.normpath(target_file_path))
        valid_target_path = (
            os.path.commonpath([abs_wd_path, target_path]) == abs_wd_path
        )
        if not valid_target_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        _, extension = os.path.splitext(target_path)
        if extension != ".py":
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_path]
        if args:
            argslist = [str(v) for v in args if v]
            command.extend(argslist)
        cmd_return = subprocess.run(
            command, text=True, cwd=abs_wd_path, timeout=30, capture_output=True
        )
        cmd_stdout = cmd_return.stdout
        cmd_stderr = cmd_return.stderr
        cmd_exitcode = cmd_return.returncode
        return_str = ""
        if cmd_exitcode != 0:
            return_str += f"Process exited with code {cmd_return}"
        if not cmd_stdout and not cmd_stderr:
            return_str += "No output produced"
        else:
            return_str += f"STDOUT: {cmd_stdout}"
            return_str += f"\nSTDERR: {cmd_stderr}"

    except Exception as e:
        return f"Error: executing Python file: {e}"

    return return_str
