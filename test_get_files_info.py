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


# def test_dir(working_dir, target_dir):
#     output = format_info(working_dir, target_dir)
#     output_split = [f for f in output.split("\n") if f]
#     abs_wd_path = os.path.abspath(working_dir)
#     abs_target_path = os.path.join(abs_wd_path, target_dir)
#     target_path = os.path.abspath(os.path.normpath(abs_target_path))
#     if not os.path.isdir(target_path):
#         assert output_split[1] == f'  Error: "{target_dir}" is not a directory'
#         return
#     valid_target_dir = os.path.commonpath([abs_wd_path, target_path]) == abs_wd_path
#
#     if not valid_target_dir:
#         assert output_split[1].startswith(f'  Error: Cannot list "{target_dir}"')
#         return
#     else:
#         if target_path == abs_wd_path:
#             assert "Result for current directory:" == output_split[0]
#         else:
#             assert f"Result for '{target_dir}' directory:" == output_split[0]
#
#         if len(output_split) > 1:
#             contents = os.listdir(target_path)
#             for f in contents:
#                 fullpath = os.path.join(target_path, f)
#                 size = os.path.getsize(fullpath)
#                 is_dir = os.path.isdir(fullpath)
#                 assert any(
#                     line.startswith(f"  - {f}: ")
#                     and str(size) in line
#                     and str(is_dir) in line
#                     for line in output_split
#                 )


print(format_info("calculator", "."))
print(format_info("calculator", "pkg"))
print(format_info("calculator", "toodles"))
print(format_info("calculator", "/bin"))
print(format_info("calculator", "../"))
