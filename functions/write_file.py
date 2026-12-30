import os

schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Writes contents at the file located at the designated file path",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "The location of the file, in file path form",
                },
                "content": {
                    "type": "string",
                    "description": "The text that will be written to the file at file_path",
                },
            },
        },
    },
}
def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        # Will be True or False
        valid_target_file_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

        if valid_target_file_path == False:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        # This makes any necessary directories automatically, if the structure already exists, this does nothing
        os.makedirs(os.path.dirname(target_file_path), exist_ok = True)

        with open(target_file_path, "w") as f:
            f.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"
