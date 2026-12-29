import os
import subprocess

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Runs the provided python file",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "The location of the python file, as a file path",
                },
                "args": {
                    "type": "list[string]",
                    "description": "Any additional arguments the user wants to run with the python file",
                },
            },
        },
    },
}
def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        # Will be True or False
        valid_target_file_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

        if valid_target_file_path == False:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if os.path.isfile(target_file_path) == False:
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if target_file_path.endswith(".py") == False:
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]
        if args != None: # If any args were given
            command.extend(args)

        process = subprocess.run(command, capture_output=True, text=True, timeout=30)

        output_text = []
        if process.returncode != 0:
            output_text.append(f"Process exited with code {process.returncode}")
        if process.stdout == None and process.stderr == None:
            output_text.append("No output produced")
        else:
            if process.stdout != None:
                output_text.append(f"STDOUT: {process.stdout}")
            if process.stderr != None:
                output_text.append(f"STDERR: {process.stderr}")
        return '\n'.join(output_text)
    except Exception as e:
        return f"Error: {e}"
