import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python script specified relative to the working directory. Arguments are optionally provided in the form of a list of strings.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python script, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Individual arguments to be provided in order.",
                ),
                description="A list of arguments for the Python script."
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        cwd_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(cwd_abs, file_path))
        valid_target_file = os.path.commonpath([cwd_abs, target_file]) == cwd_abs
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if os.path.splitext(target_file)[1] != ".py":
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]
        if args:
            command.extend(args)

        process_return = subprocess.run(command, cwd=cwd_abs, capture_output=True, text=True, timeout=30)

        output_strings = []
        if process_return.returncode != 0:
            output_strings.append(f"Process exited with code {process_return.returncode}")
        if not process_return.stdout and not process_return.stderr:
            output_strings.append("No output produced")
        if process_return.stdout:
            output_strings.append(f"STDOUT: {process_return.stdout}")
        if process_return.stderr:
            output_strings.append(f"STDERR: {process_return.stderr}")
        
        return '\n'.join(output_strings)

    except Exception as e:
        return f"Error: cannot run Python script. {e}"