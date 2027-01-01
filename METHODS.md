# Reproduction protocol

This page covers the waist, the first foot-plant test and shared footage. The elbow and movement work has its own plans, reports and scripts in [movement](movement/README.md). So does the sound study of the whole match, in [audio-forensics](audio-forensics/METHODS.md).

The scripts run offline. Timestamps start at the first displayed frame. Frame numbers and image coordinates start at zero. Time ranges exclude the endpoint.

## Inputs

Use local copies of these two Tesla videos. The [README](README.md#get-the-footage) has the download commands. Re-encoding can change file hashes, color conversions, frame numbers and audio delays.

| Source | Exact input used |
|---|---|
| [YouTube](https://www.youtube.com/watch?v=QdqXwaX1sqg) | YouTube format 401, AV1, video only, 3840 × 2160, 24000/1001 fps, 3809 frames |
| [X](https://x.com/Tesla/status/2138683271575994818) | Video 2138682827625390080, HTTP 25128, AVC, 3840 × 2026, 24 fps, 4421 frames, stereo AAC 48 kHz |

| File | Bytes | SHA-256 |
|---|---:|---|
| `show.mp4` (YouTube) | 180,029,744 | `c879568cee8da0d9b8e490a8faf8b088017bcb3cf29124a09a12e17fddd881e4` |
| `match.mp4` (X) | 515,543,664 | `c2b4db1e498b8b04ce0a6270a8ad54b3662ad28c4e47055f07313b57e15b1bf9` |

401 and HTTP 25128 are yt-dlp format names. Run `yt-dlp -F` with the page address to list what a platform offers now. A platform can replace or remove a version at any time.

[run.py](run.py) checks each file against its SHA-256 digest. If a digest differs, verify the frame count, timestamp origin, frame rate, framing and synchronization before using `--allow-other-encode`. Document any differences. The waist coordinates apply only to the 3840 × 2160 YouTube framing. In the shots both videos share, the soccer recording has a slightly wider frame.

## Run

Tested with Python 3.12.8 and FFmpeg 8.0.1 with libdav1d and libx264 on Apple silicon. Use a fresh environment. The full run produces temporary downscaled H.264 working copies. Allow a few GB of free storage and RAM.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python audit.py
python figures.py
```

These checks run without footage. The tests cover an opaque synthetic surface, missing edges, a sheen that misleads the detector, a known time alignment, a reversed sequence and deliberately corrupted result files. `audit.py` recomputes the timing counts, width ratios and shot lengths from the published tables and stops at the first disagreement. It changes nothing and cannot detect an error in the original measurements. `python audit.py --write-events` regenerates the event table. `figures.py` redraws both plots.

To rerun the analysis from the videos and compare all seven outputs, use the same environment.

```sh
python run.py show.mp4 match.mp4
for file in audio.json cuts.csv matches.csv profiles.csv neighbors.csv widths.csv joint.csv
do
    diff -u "results/$file" "replication/$file"
done
```

A rerun from the original videos on the same host matched all seven files exactly. Other software builds may round pixel values or similarities differently.

## Sound

The four intervals show visible feet during passes and changes of direction. One AI analyst reviewed silent frames and recorded the first frame of each selected foot plant in [events.json](events.json) before testing alignment. Prior listening, overlap, blur and repeated shuffles may bias the labels. No second rater checked them. The sample covers only selected contacts in these intervals.

| Match seconds | Frame interval | Marked | ±50 ms matches |
|---|---:|---:|---:|
| 7–11 | 168–263 | 10 | 4 |
| 18–21 | 432–503 | 11 | 6 |
| 133–140 | 3192–3359 | 27 | 15 |
| 169–174 | 4056–4175 | 18 | 10 |

1. FFmpeg decodes the published X audio to mono float at 24 kHz. Both source streams begin at zero. No gain, delay fitting or denoising is applied for the analysis.
2. Within each interval take a Hann-windowed short-time Fourier transform over 20 ms frames, 5 ms hop, SciPy defaults for boundary padding. Sum positive changes in magnitude between successive spectra over 2–9 kHz. Assign the later spectrum’s center time. This favors sharp events without identifying their source.
3. Pick peaks at or above the local 90th percentile, at least 100 ms apart. This gives 15, 17, 34 and 25 peaks. A plant scores one if any peak falls within the tolerance. A peak may serve more than one plant. See [events.csv](results/events.csv) for the nearest peak and signed difference.
4. Shift all plants in each interval together, wrapping at its boundaries. Draw an independent uniform integer millisecond offset for each interval. Use circular distance for both observed and shifted trials. At ±50 ms the observed count is 35 with or without wrapping.
5. The main tolerance of ±50 ms is just over one video frame. [sound.py](sound.py) samples 50,000 combinations per tolerance, NumPy seed 20270101. The upper tail uses (1 + number at least observed) / 50001. [figures.py](figures.py) also convolves the four exact discrete count distributions at 50 ms, without simulation. At fixed offsets of −2, −1, 0, +1 and +2 video frames, non-wrapping counts are 34, 34, 35, 31 and 30.

**Result.** A sharp sound occurred within 50 ms of 35 of the 66 foot plants. Random shifts produced 31.8 matches on average, and about 24% of them reached at least 35, so the evidence for synchronization is weak.

![Distribution of matches when the timing is shifted](results/diagnostics.png)

| Tolerance | Observed | Mean after shifting | Central 95% of shifted counts | Fraction at least as high |
|---|---:|---:|---:|---:|
| ±25 ms | 15 | 16.09 | 10–23 | 0.679 |
| ±50 ms | 35 | 31.80 | 24–39 | 0.237 |
| ±75 ms | 48 | 44.05 | 37–51 | 0.164 |
| ±100 ms | 54 | 50.93 | 45–57 | 0.200 |

Across all combinations of whole-millisecond shifts, the fraction reaching 35 matches at ±50 ms was 0.239. This test measures timing alone. It was neither blinded nor preregistered. The [sound study](audio-forensics/RESULTS.md) later tested foot contacts over the whole match and found no clear link either.

The model treats all relative shifts within an interval as equally plausible. Changes in movement, microphone position or background noise can violate this assumption. The reported 95% range describes shifted counts within these four intervals.

## Waist

[waist.py](waist.py) uses FFmpeg to export 11 consecutive PNGs from each covered view and from the hallway shot, reads them with OpenCV `IMREAD_GRAYSCALE` and averages each 5 × 5 neighborhood in floating point. Color conversion affects the gray levels, especially in dark areas.

| Frame | Center (x, y) | Estimated outer x limits | 1.5× inner crossings |
|---:|---|---|---|
| 162 | 2730, 1074 | 2655–2815 | 2707–2763 |
| 3411 | 1700, 1000 | 1542–1862 | 1657–1753 |

Starting at the center, take the first value in each direction above 1.5 times the mean of the central 21 pixels, searching at most 40% of the estimated width in each direction. Divide the crossing separation by the manually estimated outer width. The sensitivity grid uses five row offsets (0, ±4, ±8 pixels) and four multipliers (1.3, 1.4, 1.5, 1.6). Blank cells mean a crossing was absent. The manual silhouette bounds, including one next to a hand, are additional sources of uncertainty. These settings are correlated.

**Every frame.** The two frames above were chosen by eye. To test that choice, [widths.csv](results/widths.csv) repeats all 20 settings in each of the 11 frames per view. The waist center is interpolated between three manual anchors and the outer width W stays fixed. Anchor error can move the measured row off the spots, so some missing readings reflect tracking and not the image. Nearby frames are correlated.

**Bare joint.** Hallway frames 423–433 use anchors (1808, 1061), (1756, 1033) and (1714, 1034) at frames 423, 428 and 433. The covered views do not show which body width applies, so there are two references estimated by eye in frame 428: the lower torso at x 1634–1865 and the hip housings at x 1603–1895. Both stay fixed across the 11 frames.

The same detector gives 25–33% of the torso or 20–26% of the hips at the stated setting. These readings are too narrow, because the detector often stops at a sheen on the joint. [joint.csv](results/joint.csv) therefore records where the background visibly starts: the first pixel on each side above gray level 45, counted only if at least 20 pixels in a row are that bright. Narrower bright runs are glints on the joint and leave the row blank. Each frame uses the center row and the rows 4 and 8 pixels above it. Lower down, the joint hides the gap. These settings were chosen after viewing the frames. They give 20 of 33 rows, in 8 frames.

**Tracking check.** Use the same anchors and width W. Take a horizontal band extending 0.06 W above and below the center. Find the brightest smoothed pixel on each side between 0.14 W and 0.36 W from the center. Subtract the median of the central square (±0.06 W) from the lower of those two peaks. Repeat 0.15 W higher and lower. The waist band scores highest in all 22 frames. This is not independent evidence for a joint, because the anchors were placed on the highlights. Indoors the fabric is almost uniformly black after compression, and 21 of the 22 adjacent scores are exactly zero.

## Editing and continuity

[compare.py](compare.py) makes 960-pixel-wide proxies using FFmpeg, x264 veryfast CRF 18. It crops 30 px per side from the match before matching. Convert to grayscale and area-resize to 64 × 36, retaining rows 6–33 and columns 5–58. Center each flattened vector and divide by its Euclidean norm plus 0.00001. Take the maximum dot product against all match frames.

For cut detection, resize each uncropped proxy frame to 96 × 54 using area interpolation. Split shots where the mean absolute change across pixels and color channels exceeds 27. Thresholds of 25, 27, 30 and 35 give the same counts. At 20, fast motion triggers extra flags.

Count a whole shot as shared if it lasts at least 24 frames, every frame scores at least 0.95 and the best match advances exactly one frame at each step. These criteria were chosen while exploring the recordings. Adjacent frames are correlated. The method can miss soft cuts, compositing, other viewpoints and retiming.
