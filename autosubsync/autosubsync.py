import os
import sys
import argparse
import subprocess
import shutil

class SubSyncException(Exception):
    pass

def find_subtitle(path_without_ext: str) -> str:
    
    for ext in ['.srt', '.sub']:
        potential_path = path_without_ext + ext
        if os.path.exists(potential_path):
            return potential_path
        
    return None

def get_ffs_command():
    """
    It attempts to find the full path of the ffsubsync command (ffs).
    """
    # If 'ffs' exists in system PATH, use it directly (Linux/Docker/Global Windows)
    if shutil.which("ffs"):
        return "ffs"
    
    # If it's on Windows and not in the PATH, look in the 'Scripts' folder next to Python.
    if sys.platform == "win32":
        python_dir = os.path.dirname(sys.executable)
        
        candidates = [os.path.join(python_dir, "Scripts", "ffs.exe"),
                      os.path.join(python_dir, "ffs.exe") ]
        
        for path in candidates:
            if os.path.exists(path):
                return path
    
    # If none of these work, return the default (If it gives an error, say to the user should add a PATH)
    return "ffs"

def sync_subtitles(target_dir: str):
    
    print(f"Scanning Starting: {target_dir}\n")
    
    success_count = 0
    fail_count = 0
    skip_count = 0
    
    for root, _, files in os.walk(target_dir):
        for file in files:
            if file.lower().endswith(".mkv"):
                full_video_path = os.path.abspath(os.path.join(root, file))
                path_without_ext = os.path.splitext(full_video_path)[0]

                sub_file = find_subtitle(path_without_ext) 

                if not sub_file: 
                    print(f"[SKIPPED] No subtitles: {file}") 
                    skip_count += 1 
                    continue
                
                ext = os.path.splitext(sub_file)[1]
                synced_sub_file = path_without_ext + '_synced' + ext
                
                print(f"\nProcessing {file} -> {os.path.basename(synced_sub_file)}\n")
                
                ffs_cmd = get_ffs_command()
                
                cmd = [
                    ffs_cmd,
                    full_video_path, 
                    "-i", sub_file, 
                    "-o", synced_sub_file
                ]
                
                try:
                    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') as process:
                        
                        # Reads line by line until the process is complete.
                        for line in process.stdout:
                            # Remove line breaks with Strip
                            # Add a visual bar and space at the beginning
                            print(f"    │ {line.strip()}")
                    
                            exit_code = process.wait()
                            
                        # Check the exit code when the process is complete.
                        if exit_code == 0:
                            print(f"    └── [SUCCESS] Subtitle synchronized.")
                            success_count += 1
                        else:
                            print(f"    └── [ERROR] The process ended with the code {process.returncode}.")
                            fail_count += 1

                except subprocess.CalledProcessError as sub_error:
                    fail_count += 1
                    raise SubSyncException(f"   └── [ERROR] ffsubsync operation failed!") from sub_error

                except Exception as e:
                    print(f"    └── [CRITICAL ERROR] {e}")
                    
    print("\n" + "="*30)
    print(f"SUMMARY REPORT")
    print(f"Successful: {success_count}")
    print(f"Failed: {fail_count}")
    print(f"Skipped: {skip_count}")
    print("="*30)
                    
def main():
    
    parser = argparse.ArgumentParser(description="Synchronizes subtitles for MKV files in the given directory using 'ffsubsync.")
    
    # By using nargs='?' and default='.', ensure that if no path is given, it uses the current directory.
    parser.add_argument("path", nargs='?', default=os.getcwd(), help="The path to the directory to scan (Default: Current directory)")
    args = parser.parse_args()
    target_path = args.path

    # Check if the target path is valid
    if not os.path.isdir(target_path):
        print(f"Error: '{target_path}' is not a valid folder.")
        sys.exit(1)

    try:
        sync_subtitles(target_path)
        
    except KeyboardInterrupt:
        print("\n\nThe operation was stopped by the user.")
        sys.exit(0)
    except SubSyncException as sub_error:
        print(f"\n\nError: {sub_error}.")
        sys.exit(1)
    except Exception as error:
        sys.exit(1)
        
if __name__ == "__main__":
    main()

