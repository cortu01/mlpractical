# Google Cloud Usage Tutorial

This document has been created to help you setup a google cloud instance to be used for the MLP course using the student credit the course has acquired.
This document is non-exhaustive and many more useful information is available on the [google cloud documentation page](https://cloud.google.com/docs/).
For any question you might have, that is not covered here, a quick google search should get you what you need. Anything in the official google cloud docs should be very helpful.

> ⚠️ **WARNING**: Read these instructions carefully. You will be given $50 worth of credits and you will need to manage them properly. We will not be able to provide more credits.


### Creating Your Account and Project

1. **Create a new project:**
   - Login with your preferred Gmail account to [Google Cloud Console](https://cloud.google.com/)
   - Click on `Console` (upper right corner)
   - Click on `Select a Project` (left of the search bar at the top)
   - Click on `New Project` (right side of the pop-up)
   - Name your project: `sxxxxxxx-MLPractical` (replace `sxxxxxxx` with your student number)
   - **Make sure you are on this project before following the next steps**
2. **Retrieve your coupon:**
   - Follow the instructions in the coupon retrieval link that you received

3. **Activate your coupon:**
   - Once you receive your coupon, follow the email instructions to add it to your account

4. **Set up billing for your project:**
   - Go to the [Google Cloud Console](https://console.cloud.google.com/) and select your project
   - Click on the `Billing` tile
   - If prompted, choose the billing account created for the course when you redeemed your coupon
   - Under the billing account, click `Account Management` (left-hand side tab)
   - Verify your project appears under `Projects linked to this billing account`
   - If your project is missing, [link it to the course billing account](https://docs.cloud.google.com/billing/docs/how-to/modify-project)

### Creating an Instance Template and VM Instance

1. **Access Compute Engine:**
   - On the console page, click the menu button (three lines) at the top left corner
   - In the `Compute Engine` sub-menu, select `Instance Templates`
   - Enable `Compute Engine API` if prompted

2. **Create instance template:**
   - Click on `Create instance template`
   - Name the template: `mlpractical-1`

3. **Select location:**
   - Choose `Regional` as the location type
   - Select a region where at least one [zone offers N1+T4](https://docs.cloud.google.com/compute/docs/regions-zones/gpu-regions-zones)
   - **Note:** Each zone has a limited number of GPUs. For our large class, it's better to spread out across zones. Please check [here](#important-notes-about-gpu-selection-and-credits) if you have trouble creating the instance

4. **Configure machine:**
   - Under `Machine Configuration`, select the `GPUs` tab
   - Select **one NVIDIA T4** GPU
   - In `Machine type`, open the dropdown shown at `n1-standard-1` below and select `n1-standard-2 (2 vCPUs, 7.5 GB memory)`

   ![GPU settings with one NVIDIA T4 and the N1 machine type dropdown](figures/mlp_gpu.png)

5. **Configure boot disk:**
   - Under `Boot disk`, click `Change`
   - In the right-hand menu (under `PUBLIC IMAGES`), select:
     * Operating system: `Deep Learning on Linux`
     * Version: `Deep Learning VM with CUDA + Pytorch M132` (Ubuntu 22.04, CUDA 12.9, PyTorch 2.9, Python 3.12)
     * Boot disk type: `Balanced persistent disk` (open the dropdown shown at `Standard persistent disk` below)
     * Size: `100` GB
   - Click `Select` at the bottom

   ![Boot disk picker showing the PyTorch M132 image and the disk settings](figures/mlp_bootdisk.png)

6. **Set availability policies:**
   - Under `Availability policies`, set `VM provisioning model` to `Standard`
   - If `On host maintenance` is editable, select `Terminate VM instance` as required for N1 GPU VMs. [Google's GPU template setup](https://docs.cloud.google.com/compute/docs/instance-templates/create-instance-templates#create_an_instance_template_for_gpu_vms)
   - Optionally: `Enable display device` if you want to use a GUI (not necessary for coursework)
   - Leave other options as default
   - Click `CREATE`

7. **Create the VM instance:**
   - On the [Create an instance page](https://console.cloud.google.com/compute/instancesAdd), open `Create VM from ...` → `Instance templates`, select your template, and click `Customize`
   - Name the VM `mlpractical-1`. Choose a T4 zone in your template's region, or choose `Any` if offered. After creation, check the assigned zone on the VM instances page. [Create a VM from a template](https://docs.cloud.google.com/compute/docs/instances/create-vm-from-instance-template)

   ![Machine configuration showing the VM name, region, and zone selection](figures/vm_instance_location.png)

   - Click `CREATE`
   - Wait for the instance to start before connecting

#### Troubleshooting: GPU Quota Issues

If your instance fails to create with this error:
```
The GPUS-ALL-REGIONS-per-project quota maximum has been exceeded. Current limit: 0.0. Metric: compute.googleapis.com/gpus_all_regions.
```

Follow these steps:

1. Open [Quotas & System Limits](https://console.cloud.google.com/iam-admin/quotas), then select your project and filter for `Compute Engine API`
2. Select `GPUs (all regions)` or the regional `NVIDIA T4 GPUs` quota, whichever is too low, and click `Edit`. [GPU quota](https://docs.cloud.google.com/compute/resource-usage#gpu_quota)

   ![Google's quota documentation showing the Edit action and the new value field](figures/increase_quota.png)

3. In the box that opens on the right:
   - Set `New value` to `1`. Choose `Apply for higher quota` if prompted
   - In the description, mention: "Need GPU for machine learning coursework"

4. Enter any requested details and click `Submit request`. [Request a quota adjustment](https://docs.cloud.google.com/docs/quotas/view-manage#requesting_higher_quota)

5. Wait for approval, then verify the quota limit is set to 1

6. Retry creating the VM instance using your template


#### Important Notes About GPU Selection and Credits

**GPU Selection:**
- Try to first select **1 x T4 GPU** (other GPUs can be much more expensive)
- If a zone is out of T4 capacity, try another zone in your template's region. If you switch regions, create a regional template there and check its T4 quota
- If a T4 is unavailable, you can choose another GPU type. Check that your machine type and boot disk image support it, and review the full VM cost before creating it.
- Be patient here. If you repeatedly get an error of no gpu availability, try again after some time.

**Credit Management:**
- Check your remaining credit and estimate the cost of the full VM, including the GPU and disk. [Google Cloud pricing calculator](https://cloud.google.com/products/calculator)
- Billing counts ONLY when the machine is running (there are billing costs for keeping the disk, but this cost is small compared to the cost of running the machine. You can delete everything after you are absolutely certain you don't need it anymore)
- Turn off your instance when you finish using it
- **Tip:** Complete all coding locally, then use the cloud only for running experiments


### Logging Into Your Instance via Terminal

**Prerequisites:** Open a DICE terminal window (or your local environment). The download below is for Linux x86-64. For another platform, follow the [Google Cloud CLI installation guide](https://docs.cloud.google.com/sdk/docs/install-sdk/).

1. **Download gcloud toolkit:**
   ```bash
   curl -fLO https://dl.google.com/dl/cloudsdk/channels/rapid/downloads/google-cloud-cli-linux-x86_64.tar.gz
   ```

2. **Install gcloud toolkit:**
   ```bash
   tar -xzf google-cloud-cli-linux-x86_64.tar.gz && bash google-cloud-sdk/install.sh
   ```
   - Follow the installer prompts to add `gcloud` to your PATH, then open a new terminal

3. **Authenticate:**
   ```bash
   gcloud auth login
   ```
   - Follow the prompts to get a token for your current machine

4. **Set your active project:**
   ```bash
   gcloud config set project PROJECT_ID
   ```
   - Replace `PROJECT_ID` with your actual project ID
   - Find your project ID in the projects dropdown menu at the top of Google Compute Engine

5. **Connect to your instance:**
   - Ensure your VM is running in the Compute Engine window
   - Replace `ZONE` with the VM's zone shown on **VM instances**, then run the command below. [Connect to a Linux VM](https://docs.cloud.google.com/compute/docs/connect/standard-ssh)

   ```bash
   gcloud compute ssh mlpractical-1 --zone=ZONE
   ```

6. **Set up SSH key:**
   - Add a password for your SSH key (and remember it!)
   - Re-enter the password when prompted to unlock your SSH key

7. **Verify GPU installation:**
    - The PyTorch image includes the NVIDIA driver. Run the following on the VM. [Deep Learning VM images](https://docs.cloud.google.com/deep-learning-vm/docs/images)
    ```bash
    nvidia-smi
    ```
    - This should report 1 GPU
    - If not, the driver installation may have failed (see troubleshooting section)

8. **Test PyTorch GPU access:**
    ```bash
    python3 -c 'import torch; print(torch.cuda.is_available())'
    ```
    - Should return `True`

9. **Clone the mlpractical repository:**
    - Replace `COURSE_BRANCH` and `COURSE_REPOSITORY_URL` with the details supplied by the course
    ```bash
    git clone --branch COURSE_BRANCH COURSE_REPOSITORY_URL ~/mlpractical
    cd ~/mlpractical
    ```

10. **Test GPU training:**
    ```bash
    python3 train_evaluate_emnist_classification_system.py --filepath_to_arguments_json_file experiment_configs/emnist_tutorial_config.json
    ```
    - You should see an experiment running using the GPU
    - Once you see training use the GPU, press `Ctrl+C` to finish the check. The archived tutorial can fail to reopen its saved checkpoint on PyTorch 2.9. [PyTorch checkpoint loading](https://docs.pytorch.org/docs/2.9/notes/serialization.html#torch-load-with-weights-only-true)

**✓ Success!** You are now ready to run your experiments.

**To log out:** Type `exit` in the terminal

### Managing Your Instance

#### Stopping Your Instance

> ⚠️ **IMPORTANT:** Always stop your instance when you finish using it. Closing SSH leaves the VM running. [Stop or restart a VM](https://docs.cloud.google.com/compute/docs/instances/stop-start-instance)

**To stop your instance:**
1. Go to `Compute Engine` → `VM instances` on Google Cloud Platform
2. Select your instance
3. Click `Stop`

#### Future SSH Access

To access your instance in future sessions, run the same `gcloud compute ssh` command.

## Copying Data To and From Your Instance

For detailed instructions on transferring files:

- **Official documentation:** [Transferring files to VMs from Linux, macOS and Windows](https://cloud.google.com/compute/docs/instances/transfer-files?hl=en)
- **Copying data guide:** [Google Cloud copying data](https://cloud.google.com/filestore/docs/copying-data)
- **SSH key setup:** [Setting up SSH keys (Linux or macOS)](https://cloud.google.com/compute/docs/instances/access-overview?hl=en)
- **Using rsync:** See this [Stack Overflow post](https://stackoverflow.com/questions/27857532/rsync-to-google-compute-engine-instance-from-jenkins) for copying from local machine to Google instance

## Running Experiments Over SSH

**Problem:** If your SSH connection fails while running an experiment, the experiment is normally killed.

**Solution:** Use `screen` to create persistent sessions that keep running even when disconnected.

### Using Screen

**Create a new session:**
```bash
screen
```

**List all available sessions:**
```bash
screen -ls
```

**Reattach to a session:**
```bash
screen -d -r screen_id
```
(Replace `screen_id` with the ID of the session you want to enter)

**Keyboard shortcuts while in a session:**
- `Ctrl+A` then `Esc` - Pause process and enable scrolling
- `Ctrl+A` then `D` - Detach from session while leaving it running (reattach later with `screen -r`)
- `Ctrl+A` then `N` - Switch to next session
- `Ctrl+A` then `C` - Create a new session

**Alternatives:** You can also use `nohup` or `tmux`. Consult online tutorials to learn these tools.

## Troubleshooting

### Common Issues and Solutions

| Error | Solution |
| --- | --- |
| SSH exits with code `255` | Run the same `gcloud compute ssh` command with `--troubleshoot`. [SSH troubleshooting](https://docs.cloud.google.com/compute/docs/troubleshooting/troubleshooting-ssh-errors) |
| `gcloud command not found` | Open a fresh terminal. If the error persists, check that the installer added `google-cloud-sdk/bin` to PATH. [Install the Google Cloud CLI](https://docs.cloud.google.com/sdk/docs/install-sdk/) |
| `Access blocked: authorisation error` after `gcloud auth login` | Confirm that you are signing in with the account you used to set up the project. Follow [Google's CLI authentication steps](https://docs.cloud.google.com/sdk/docs/authenticate). |
| ```ModuleNotFoundError: No module named 'GPUtil'``` | Install the GPUtil package and you should be able to run the script afterwards: ```pip install GPUtil``` |
| `nvidia-smi` cannot communicate with the NVIDIA driver | Check that the VM has a T4 and uses the PyTorch image selected above. [GPU troubleshooting](https://docs.cloud.google.com/compute/docs/troubleshooting/troubleshooting-gpus) |
| ```module 'torch' has no attribute 'cuda'``` | You most probably have a file named ```torch.py``` in your current directory. Rename it to something else and try again. You might need to run the setup again. Else ```import torch``` will be calling this file instead of the PyTorch library and thus causing a conflict. |
