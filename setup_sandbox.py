from cProfile import label
import sys
from unicodedata import name
from daytona import Daytona, CreateSandboxFromSnapshotParams, Resources, Image, DaytonaConfig
from dotenv import dotenv_values


config = dotenv_values(".env")


def setup_braindocs_sandbox(daytona):


    # Step 1: Find the sandbox by Name
    sandbox = daytona.get('BrainyDocs')

    # If Sandbox does not exist, create a new Sandbox
    if sandbox is None:
        print("No sandbox found")

        #Create sandbox using the pre-built snapshotimage
        print("\n=== Creating Sandbox from Pre-built Image ===")
        sandbox = daytona.create(CreateSandboxFromSnapshotParams(name="BrainyDocs", snapshot="doc_2_video:debian"))

        print(f"Sandbox with Name: {sandbox.name} and ID: {sandbox.id} Created")
    
    else:
        print(f'Sandbox with Name: {sandbox.name} and ID: {sandbox.id} found.')

    # Start Sandbox
    sandbox.start()

    print("Installing conversion tools...")

    # Step 2: Update package list
    print('Updating package list...')
    update_result = sandbox.process.exec('sudo apt-get update')

    if update_result.exit_code != 0:
        print(f'Failed to update package list: {update_result.result}')
        return sandbox

    
    # Step 3: Install all conversion tools in one command for efficiency
    print('Installing conversion tools (this may take several minutes)...')
    install_command = 'sudo apt-get install -y ffmpeg imagemagick pandoc libreoffice-writer libreoffice-impress libreoffice-calc ghostscript poppler-utils --no-install-recommends'

    install_result = sandbox.process.exec(install_command)
    if install_result.exit_code != 0:
        print(f'Failed to install conversion tools: {install_result.result}')
        return sandbox

    print('All conversion tools installed successfully.')

    # Step 4: Configure ImageMagick (often has security restrictions)
    print('Configuring ImageMagick...')
    imagemagick_config = "sudo sed -i 's/rights=\"none\" pattern=\"PDF\"/rights=\"read|write\" pattern=\"PDF\"/' /etc/ImageMagick-6/policy.xml && sudo sed -i 's/rights=\"none\" pattern=\"EPS\"/rights=\"read|write\" pattern=\"EPS\"/' /etc/ImageMagick-6/policy.xml && sudo sed -i 's/rights=\"none\" pattern=\"PS\"/rights=\"read|write\" pattern=\"PS\"/' /etc/ImageMagick-6/policy.xml && sudo sed -i 's/rights=\"none\" pattern=\"XPS\"/rights=\"read|write\" pattern=\"XPS\"/' /etc/ImageMagick-6/policy.xml"

    config_result = sandbox.process.exec(imagemagick_config)
    if config_result.exit_code != 0:
        print(f'ImageMagick configuration had warnings (this is often normal): {config_result.result}')
        return sandbox

    # Install python packages
    print('Installing python-dotenv...')
    python_dotenv_install = 'pip install python-dotenv==1.0.1'
    python_dotenv_result = sandbox.process.exec(python_dotenv_install)
    if python_dotenv_result.exit_code != 0:
        print(f'Failed to install python-dotenv: {python_dotenv_result.result}')
        return sandbox

    print('Installing pdf2image...')
    pdf2image_install = 'pip install pdf2image==1.17.0'
    pdf2image_result = sandbox.process.exec(pdf2image_install)
    if pdf2image_result.exit_code != 0:
        print(f'Failed to install pdf2image: {pdf2image_result.result}')
        return sandbox

    print('Installing azure-storage-blob...')
    azure_storage_blob_install = 'pip install azure-storage-blob==12.21.0'
    azure_storage_blob_result = sandbox.process.exec(azure_storage_blob_install)
    if azure_storage_blob_result.exit_code != 0:
        print(f'Failed to install azure-storage-blob: {azure_storage_blob_result.result}')
        return sandbox

    # Step 6: Verify all installations
    print('\n=== Verifying installations ===')

    # Test FFmpeg
    print('Testing FFmpeg...')
    ffmpeg_result = sandbox.process.exec('ffmpeg -version | head -n 1')
    print(f'✓ FFmpeg: {ffmpeg_result.result}')

    # Test ImageMagick
    print('Testing ImageMagick...')
    imagemagick_result = sandbox.process.exec('convert -version | head -n 1')
    print(f'✓ ImageMagick: {imagemagick_result.result}')
 
    # Test Pandoc
    print('Testing Pandoc...')
    pandoc_result = sandbox.process.exec('pandoc --version | head -n 1')
    print(f'✓ Pandoc: {pandoc_result.result}')

    # Test LibreOffice
    print('Testing LibreOffice...')
    libreoffice_result = sandbox.process.exec('libreoffice --version')
    print(f'✓ LibreOffice: {libreoffice_result.result}')

    # Test MarkItDown (from the base image)
    print('Testing MarkItDown...')
    markitdown_result = sandbox.process.exec('markitdown --help | head -n 2')
    print(f'✓ MarkItDown: {markitdown_result.result}')

    # Testing Installation of Python Packages
    print('Testing python-dotenv...')
    python_dotenv_result = sandbox.process.exec('pip list | grep python-dotenv')
    print(f'✓ python-dotenv: {python_dotenv_result.result}')

    print('Testing pdf2image...')
    pdf2image_result = sandbox.process.exec('pip list | grep pdf2image')
    print(f'✓ pdf2image: {pdf2image_result.result}')

    print('Testing azure-storage-blob...')
    azure_storage_blob_result = sandbox.process.exec('pip list | grep azure-storage-blob')
    print(f'✓ azure-storage-blob: {azure_storage_blob_result.result}')


    print('\n=== Setup Complete ===')
    print('\n🎉 All conversion tools are ready to use!')

    return sandbox


# Run the setup
if __name__ == '__main__':
    try:
        # Define the configuration
        config = DaytonaConfig(api_key=config["DAYTONA_API_KEY"])

        # Initialize the Daytona client
        daytona = Daytona(config)

        # # Create and setup Sandbox
        sandbox =setup_braindocs_sandbox(daytona)

        # Stop Sandbox
        sandbox.stop()

    except Exception as error:
        print(f'Setup failed: {error}')
        sys.exit(1)