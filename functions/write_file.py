import os


def write_file(working_directory, file_path, content):
    try:
        abs_wd_path = os.path.abspath(working_directory)
        target_file_path = os.path.join(abs_wd_path, file_path)
        target_path = os.path.abspath(os.path.normpath(target_file_path))
        valid_target_path = (
            os.path.commonpath([abs_wd_path, target_path]) == abs_wd_path
        )
        if not valid_target_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        if not os.path.isfile(target_path) and not os.path.isdir(
            os.path.dirname(target_path)
        ):
            os.makedirs(os.path.dirname(target_path))

        with open(target_path, "w") as f:
            f.write(content)

        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )

    except Exception as e:
        return f"Error: {e}"
