# Offline firmware inventory — T1

This tool records reproducible fingerprints for locally supplied research inputs without modifying them. No vendor, device, version or specific sample is required.

1. Obtain research inputs lawfully, subject to the applicable terms and law.
2. Place the input in the ignored local `firmware/` directory, not on a camera SD card.
3. Build the image and run the offline inventory (replace `sample.bin` with your local filename):

```sh
docker compose build
docker compose run --rm -T dev python /opt/kurobako/scripts/firmware_inventory.py sample.bin
```

The report records filename, size, SHA-1 and SHA-256. It does not authenticate the input or verify its embedded device model or version. SHA-1 is for legacy comparisons only. Use `--expected-sha256` only with an independently trusted reference hash.

Keep sample-specific metadata, provenance and fingerprints in the ignored local workspace:

```sh
docker compose run --rm -T dev python /opt/kurobako/scripts/firmware_inventory.py sample.bin > workspace/firmware-inventory.json
```

Automated tests use synthetic data only. Neither original nor modified firmware, proprietary dumps, calibration data nor sample-specific reports are distributed. No physical camera access or flashing is part of T1.
