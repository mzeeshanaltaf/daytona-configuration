import sys
import time
from daytona import Daytona, CreateSandboxFromSnapshotParams, Resources, Image, DaytonaConfig, CreateSandboxFromSnapshotParams, CreateSnapshotParams
from dotenv import dotenv_values


config = dotenv_values(".env")


# Run the setup
if __name__ == '__main__':
    try:

        # Define the configuration
        config = DaytonaConfig(api_key=config["DAYTONA_API_KEY"])

        # Initialize the Daytona client
        daytona = Daytona(config)

        # Get the list of Sandboxes
        result = daytona.list()
        
        # If Sandbox(es exist, print the configuration details of Sandboxes
        if len(result) > 0:

            print(f"{len(result)} sandbox(es) with below configuration already exists.\n")

            for sandbox in result:
                print("*"*50)
                print("Sandbox ID:", sandbox.id)
                print("Sandbox Name:", sandbox.snapshot)
                print(f"Sandbox Configuration: vCPU - {sandbox.cpu}, Memory - {sandbox.memory}GiB, Storage - {sandbox.disk}GiB")
                print("Sandbox State:", sandbox.state.value)
                print("*"*50)
        
        # If Sandbox(es) do not exist, create a new Sandbox
        else:
        
            # Generate unique name for the snapshot to avoid conflicts
            snapshot_name = f"doc_2_video:debian"
            
            # Image configuration for the snapshot
            image = (
                Image.debian_slim('3.12')
                .pip_install(["numpy", "pandas", "matplotlib", "scipy", "scikit-learn", "jupyter"])
                .run_commands("su -", "apt update", "apt install sudo"))

            # Resource configuration for the snapshot
            resources = Resources(
                cpu=4,  # 4 CPU cores
                memory=8,  # 8GB RAM
                disk=8,  # 8GB disk space
            )

            # Create a Snapshot with custom resources
            daytona.snapshot.create(
                CreateSnapshotParams(
                    name=snapshot_name,
                    image=image,
                    resources=resources
                ),
                on_logs=print,
            )

            # Create sandbox using the pre-built snapshotimage
            print("\n=== Creating Sandbox from Pre-built Image ===")
            sandbox = daytona.create(CreateSandboxFromSnapshotParams(snapshot=snapshot_name))

            print(f"Sandbox with ID: {sandbox.id} Created")

            # Stop Sandbox
            sandbox.stop()

    except Exception as error:
        print(f'Setup failed: {error}')
        sys.exit(1)