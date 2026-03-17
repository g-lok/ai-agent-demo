import os

from functions.get_files_info import get_files_info


def format_info(working_dir, target_dir):
    fmt_string = (
        f"Result for {f"'{target_dir}'" if target_dir != '.' else 'current'} directory:"
    )
    f_str = get_files_info(working_dir, target_dir)
    if "\n" in f_str:
        flist = [f for f in f_str.split("\n") if f]
        for f in flist:
            fmt_string += f"\n  {f}"
    else:
        fmt_string += f"\n  {f_str}"
    return fmt_string


print(format_info("calculator", "."))
print(format_info("calculator", "pkg"))
print(format_info("calculator", "toodles"))
print(format_info("calculator", "/bin"))
print(format_info("calculator", "../"))
