import os
import subprocess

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