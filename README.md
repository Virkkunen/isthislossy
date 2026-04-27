# Is This Lossy?
A lightweight python script to scan a music library and identify potentially upscaled/lossy FLAC files
(eg. .mp3 files transcoded to .flac)

## Requirements
- Python 3.x
- `numpy`
- `soundfile`

## Installation
Clone this repository or just download `isthislossy.py` and `requirements.txt`.
 
You can install the required dependencies using your system's package manager or by creating a virtual environment:

```py
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

## Usage
Run the script from your terminal and point it to the directory containing your flacs:

```sh
python isthislossy.py "/home/vrkknn/music"
```

The script will create a `.csv` file in the current directory with the results of the scan.

## How it works
The script grabs a 30 second chunk from the middle of each file and runts a fast Fourier transform to 
analyse the frequency spectrum and calculates where the signal permanently drops 75dB below the loudest
peak. If the file has a hard cutoff below 16500Hz, the script will flag it as a potential upscale.

```sh
❯ python isthislossy.py "/home/vrkknn/Music/"
Scanning directory: /home/vrkknn/Music/
Results will be saved to: /home/vrkknn/scan_results_2026-04-27_190839.csv

[76/3197] FLAG: 09. The Hardest Button to Button.flac        (Cutoff: 14936 Hz)
[359/3197] FLAG: 01. Dug Your Grave.flac                     (Cutoff: 16479 Hz)
[519/3197] FLAG: 01. Untitled (2025 Remaster).flac           (Cutoff: 15143 Hz)
[520/3197] FLAG: 04. Untitled (FFFFF Version).flac           (Cutoff: 11412 Hz)
[536/3197] Checked: 02. Creep.flac                           (Cutoff: 22050 Hz)
```
Checking `01. Dug Your Grave.flac` using a spectrum analyser:

![](assets/01.png)

# On False Positives
This script is a great baseline for identifying potentially transcoded files, however you should expect some false positives. It will likely flag:
- **Vintage recordings** (due to the hardware limitations of the era)
- **Acoustic tracks** (instruments naturally lacking high frequencies)
- **LoFi music** (intentional use of low-pass filters)

Always use these results as a starting point for proper analysis.