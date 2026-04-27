import sys
import numpy as np
import soundfile as sf
from pathlib import Path
import csv
import argparse
from datetime import datetime

def analyse_audio(file_path):
  try:
    info = sf.info(file_path)
    sample_rate = info.samplerate
    total_frames = info.frames

    duration = 30
    frames_to_read = int(duration * sample_rate)
    start_frame = max(0, (total_frames - frames_to_read) // 2)
    
    data, _ = sf.read(file_path, start=start_frame, frames=frames_to_read, dtype='float32', always_2d=True)

    # downmix stereo
    if data.shape[1] > 1:
      data = np.mean(data, axis=1)
    else:
      data = data[:, 0]

    window = np.hanning(len(data))
    data = data * window

    # analyse db, not spectral rolloff
    magnitude_spectrum = np.abs(np.fft.rfft(data))
    freqs = np.fft.rfftfreq(len(data), 1 / sample_rate)
    db_spectrum = 20 * np.log10(magnitude_spectrum + 1e-10)
    window_size = max(1, int(50 / (sample_rate / len(data))))
    smoothed_db = np.convolve(db_spectrum, np.ones(window_size)/window_size, mode='same')
    peak_db = np.max(smoothed_db)
    threshold_db = peak_db - 75
    active_indicies = np.where(smoothed_db > threshold_db)[0]

    if len(active_indicies) > 0:
      rolloff_freq = freqs[active_indicies[-1]]
    else:
      rolloff_freq = 0

    return rolloff_freq

  except Exception as e:
    print(f"Error processing {file_path}: {e}")
    return None

def main():
    parser = argparse.ArgumentParser(description="Analyze FLAC files for potential lossy frequency cutoffs.")
    parser.add_argument("directory", help="Directory to scan")
    args = parser.parse_args()

    directory = args.directory
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    output_file = f"scan_results_{timestamp}.csv"

    print(f"Scanning directory: {directory}")
    print(f"Results will be saved to: {output_file}\n")

    flac_files = list(Path(directory).rglob("*.flac"))
    total_files = len(flac_files)
    results = []

    for i, file_path in enumerate(flac_files, 1):
        rolloff = analyse_audio(file_path)

        if rolloff is not None:
            is_flagged = rolloff <= 16500

            results.append({
                "File Path": str(file_path),
                "Filename": file_path.name,
                "Cutoff Frequency (Hz)": round(rolloff),
                "Potential Upscale": "Yes" if is_flagged else " "
            })

            if is_flagged:
                print(f"\r[{i}/{total_files}] FLAG: {file_path.name[:40].ljust(40)} (Cutoff: {rolloff:.0f} Hz)".rjust(80))
            else:
                sys.stdout.write(f"\r[{i}/{total_files}] Checked: {file_path.name[:40].ljust(40)} (Cutoff: {rolloff:.0f} Hz)")
                sys.stdout.flush()

    print("\n\n<-- Scan Complete -->")

    try:
        with open(output_file, mode='w', newline='', encoding='utf-8') as csv_file:
            fieldnames = ["File Path", "Filename", "Cutoff Frequency (Hz)", "Potential Upscale"]
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(results)
        print(f"Successfully saved detailed results to: {output_file}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")

if __name__ == "__main__":
  main()