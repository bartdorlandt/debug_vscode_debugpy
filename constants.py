"""PoP data shared by pops.py and pops_logging.py."""

# Latency probe results per PoP, in milliseconds. A probe that times out is stored as -1.
POPS = [
    {"name": "ams", "region": "eu", "samples": [12, 14, 11, 13, 15]},
    {"name": "fra", "region": "eu", "samples": [9, 10, 9, 11, 10]},
    {"name": "lon", "region": "eu", "samples": [16, 15, 17, 18, 16]},
    {"name": "par", "region": "eu", "samples": [14, 13, -1, -1, -1]},
    {"name": "nyc", "region": "us", "samples": [78, 80, 79, 81, 77]},
    {"name": "iad", "region": "us", "samples": [85, 84, 86, 83, 88]},
    {"name": "sjc", "region": "us", "samples": [142, 140, 145, 141, 139]},
    {"name": "gru", "region": "sa", "samples": [190, 195, 188, 192, 191]},
    {"name": "sin", "region": "ap", "samples": [160, 162, 158, 161, 159]},
    {"name": "hkg", "region": "ap", "samples": [170, 168, 172, 171, 169]},
    {"name": "syd", "region": "ap", "samples": [180]},
    {"name": "jnb", "region": "af", "samples": [210, 205, 208, 212, 207]},
]

# Latency budget per region, in milliseconds.
BUDGET_MS = {"eu": 30, "us": 150, "sa": 200, "ap": 180, "af": 220}
