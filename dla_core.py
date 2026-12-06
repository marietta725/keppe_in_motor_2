"""Shared lattice-DLA simulation for Tasks 1.1–1.4."""

from collections.abc import Callable
from typing import Literal

import numpy as np


StartMode = Literal["random", "circle"]
FrameCallback = Callable[[np.ndarray, tuple[int, int] | None], None]


def _random_empty_site(
    cluster: np.ndarray, rng: np.random.Generator
) -> tuple[int, int]:
    """Choose an empty grid site uniformly by rejection sampling."""
    size = cluster.shape[0]
    while True:
        x = int(rng.integers(size))
        y = int(rng.integers(size))
        if not cluster[x, y]:
            return x, y


def simulate_dla(
    L: int = 200,
    n_walkers: int = 1000,
    start_mode: StartMode = "random",
    random_seed: int | None = 42,
    frame_callback: FrameCallback | None = None,
    n_animated_walkers: int = 0,
    frame_stride: int = 250,
    max_frames_per_walker: int = 20,
) -> np.ndarray:
    """Return a DLA cluster, optionally reporting frames to a callback."""
    if start_mode not in ("random", "circle"):
        raise ValueError("start_mode must be 'random' or 'circle'")
    if frame_callback is not None and frame_stride < 1:
        raise ValueError("frame_stride must be positive")

    size = L + 1
    center = size // 2
    cluster = np.zeros((size, size), dtype=bool)
    attachment_sites = np.zeros((size, size), dtype=bool)
    cluster[center, center] = True

    # The attachment mask marks empty sites that touch the cluster.
    attachment_sites[(center - 1) % size, center] = True
    attachment_sites[(center + 1) % size, center] = True
    attachment_sites[center, (center - 1) % size] = True
    attachment_sites[center, (center + 1) % size] = True

    rng = np.random.default_rng(random_seed)
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
    max_radius = 0.0

    if frame_callback is not None:
        frame_callback(cluster, None)

    for walker_index in range(n_walkers):
        if start_mode == "random":
            x, y = _random_empty_site(cluster, rng)
        else:
            # Round a random point on the R+1 circle to its nearest grid site.
            radius = max_radius + 1.0
            while True:
                angle = rng.uniform(0.0, 2.0 * np.pi)
                x = int(round(center + radius * np.cos(angle))) % size
                y = int(round(center + radius * np.sin(angle))) % size
                if not cluster[x, y]:
                    break

        record_walker = (
            frame_callback is not None and walker_index < n_animated_walkers
        )
        if record_walker:
            frame_callback(cluster, (x, y))

        step_count = 0
        recorded_steps = 0
        while not attachment_sites[x, y]:
            dx, dy = directions[int(rng.integers(4))]
            x = (x + dx) % size
            y = (y + dy) % size
            step_count += 1

            if (
                record_walker
                and step_count % frame_stride == 0
                and recorded_steps < max_frames_per_walker
            ):
                frame_callback(cluster, (x, y))
                recorded_steps += 1

        cluster[x, y] = True
        attachment_sites[x, y] = False

        neighbors = (
            ((x - 1) % size, y),
            ((x + 1) % size, y),
            (x, (y - 1) % size),
            (x, (y + 1) % size),
        )
        for nx, ny in neighbors:
            if not cluster[nx, ny]:
                attachment_sites[nx, ny] = True

        if frame_callback is not None:
            # Show the newly attached particle as part of the cluster.
            frame_callback(cluster, None)

        # Measure extension using the shortest displacement on the torus.
        dx = abs(x - center)
        dy = abs(y - center)
        dx = min(dx, size - dx)
        dy = min(dy, size - dy)
        max_radius = max(max_radius, float(np.hypot(dx, dy)))

    return cluster
