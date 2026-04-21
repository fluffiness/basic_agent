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
    try:
        cwd_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(cwd_abs, directory))
        valid_target_dir = os.path.commonpath([cwd_abs, target_dir]) == cwd_abs
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        ls_dir_list = []
        for item in os.listdir(target_dir):
            item_path = os.path.join(target_dir, item)
            ls_dir_list.append(
                f"- {item}: file_size={os.path.getsize(item_path)} bytes, is_dir={os.path.isdir(item_path)}"
            )
        return '\n'.join(ls_dir_list)
    except Exception as e:
        return f"Error: cannot get file info. {e}"

