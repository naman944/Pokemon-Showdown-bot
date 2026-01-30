import subprocess
import os
import time

TOTAL_MATCHES = 10   # you can change this to 1, 10, 100, 1000
wins = 0
losses = 0

REPLAY_DIR = "replays"

# -------------------------
# Setup replay directory
# -------------------------
if os.path.exists(REPLAY_DIR):
    for f in os.listdir(REPLAY_DIR):
        os.remove(os.path.join(REPLAY_DIR, f))
else:
    os.mkdir(REPLAY_DIR)

# -------------------------
# Run matches
# -------------------------
for i in range(TOTAL_MATCHES):
    print(f"Running match {i + 1}/{TOTAL_MATCHES}...")

    # Run one battle
    subprocess.run(
        [
            "python",
            "driver.py",
            "battle",
            "ai1",
            "ai4",
            "--n", "1",
            "--replay"
        ],
        stdout=subprocess.DEVNULL,   # hide spam
        stderr=subprocess.DEVNULL
    )

    # -------------------------
    # Wait for replay (polling)
    # -------------------------
    timeout = 5  # seconds
    start_time = time.time()
    replay_files = []

    while time.time() - start_time < timeout:
        replay_files = os.listdir(REPLAY_DIR)
        if replay_files:
            break
        time.sleep(0.2)

    # -------------------------
    # Handle missing replay
    # -------------------------
    if not replay_files:
        print("⚠️  No replay generated (battle failed or timed out)")
        losses += 1
        continue

    # -------------------------
    # Read latest replay
    # -------------------------
    replay_files.sort(
        key=lambda x: os.path.getmtime(os.path.join(REPLAY_DIR, x))
    )
    latest = replay_files[-1]

    with open(os.path.join(REPLAY_DIR, latest), "r") as f:
        content = f.read()

    # -------------------------
    # Determine winner
    # -------------------------
    if "|win|ai1" in content:
        wins += 1
    else:
        losses += 1

# -------------------------
# Results
# -------------------------
print("\n===== RESULTS =====")
print(f"Total matches: {TOTAL_MATCHES}")
print(f"Wins: {wins}")
print(f"Losses: {losses}")

if TOTAL_MATCHES > 0:
    print(f"Win rate: {(wins / TOTAL_MATCHES) * 100:.2f}%")