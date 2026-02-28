"""
Create Lambda deployment package with dependencies
"""
import zipfile
import os
from pathlib import Path

def create_deployment_zip():
    """Create deployment zip with all dependencies"""
    
    # Define paths
    package_dir = Path('package')
    output_zip = Path('processing-lambda-new.zip')
    
    # Remove existing zip if it exists
    if output_zip.exists():
        try:
            output_zip.unlink()
            print(f"Removed existing {output_zip}")
        except PermissionError:
            print(f"Warning: Could not remove existing {output_zip}, will overwrite")
            pass
    
    # Create zip file
    print(f"Creating {output_zip}...")
    with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add all files from package directory
        file_count = 0
        for root, dirs, files in os.walk(package_dir):
            for file in files:
                file_path = Path(root) / file
                arcname = file_path.relative_to(package_dir)
                zipf.write(file_path, arcname)
                file_count += 1
                if file_count % 100 == 0:
                    print(f"  Added {file_count} files...")
        
        print(f"  Total files from package: {file_count}")
    
    # Get zip file size
    zip_size_mb = output_zip.stat().st_size / (1024 * 1024)
    print(f"\nDeployment package created: {output_zip}")
    print(f"Size: {zip_size_mb:.2f} MB")
    print(f"Total files: {file_count}")

if __name__ == '__main__':
    create_deployment_zip()
