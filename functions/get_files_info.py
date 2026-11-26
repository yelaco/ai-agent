import os
from collections.abc import Callable

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        is_valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )
        if not is_valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        return "\n".join(map(extract_info(target_dir), os.listdir(target_dir)))
    except Exception as e:
        return f"Error: {e}"


def extract_info(parent_dir: str) -> Callable[[str], str]:
    def get_file_info(file_name: str) -> str:
        file_path = os.path.join(parent_dir, file_name)
        file_size = os.path.getsize(file_path)
        is_dir = os.path.isdir(file_path)
        return f"- {file_name}: file_size={file_size} bytes, is_dir={is_dir}"

    return get_file_info
