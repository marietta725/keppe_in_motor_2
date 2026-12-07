"""Shared lattice-DLA simulation for Task 2.3 in three dimensions."""

from collections.abc import Callable
from typing import Literal

import numpy as np


StartMode3D = Literal["random", "sphere"]
FrameCallback3D = Callable[[np.ndarray, tuple[int, int, int] | None], None]


def _random_empty_site(
    cluster: np.ndarray, rng: np.random.Generator
) -> tuple[int, int, int]:
    """Choose an empty lattice site uniformly by rejection sampling."""
    size = cluster.shape[0]
    while True:
        x, y, z = (int(rng.integers(size)) for _ in range(3))
        if not cluster[x, y, z]:
            return x, y, z


def _sphere_site(
    center: int, radius: float, size: int, cluster: np.ndarray,
    rng: np.random.Generator,
) -> tuple[int, int, int]:
    """Choose an empty lattice site by rounding a uniform random sphere point."""
    while True:
        azimuth = rng.uniform(0.0, 2.0 * np.pi)
        vertical = rng.uniform(-1.0, 1.0)
        horizontal = np.sqrt(1.0 - vertical * vertical)
        x = int(round(center + radius * horizontal * np.cos(azimuth))) % size
        y = int(round(center + radius * horizontal * np.sin(azimuth))) % size
        z = int(round(center + radius * vertical)) % size
        if not cluster[x, y, z]:
            return x, y, z


def simulate_dla_3d(
    L: int = 40,
    n_walkers: int = 500,
    start_mode: StartMode3D = "random",
    random_seed: int | None = 42,
    frame_callback: FrameCallback3D | None = None,
    n_animated_walkers: int = 8,
    frame_stride: int = 100,
    max_frames_per_walker: int = 8,
    attachment_stride: int = 5,
) -> np.ndarray:
    """Grow a 3D DLA cluster with periodic boundaries.

    ``random`` starts walkers at uniformly chosen empty sites. ``sphere``
    starts them on a sphere one grid spacing beyond the cluster's current
    maximum radius. If supplied, ``frame_callback`` receives the cluster and
    optional walker coordinates for selected animation frames.
    """
    if L < 2:
        raise ValueError("L must be at least 2")
    if n_walkers < 0:
        raise ValueError("n_walkers cannot be negative")
    if start_mode not in ("random", "sphere"):
        raise ValueError("start_mode must be 'random' or 'sphere'")
    if frame_callback is not None and (frame_stride < 1 or attachment_stride < 1):
        raise ValueError("frame and attachment strides must be positive")

    size = L + 1
    center = size // 2
    cluster = np.zeros((size, size, size), dtype=bool)
    attachment_sites = np.zeros_like(cluster)
    cluster[center, center, center] = True
    directions = (
        (-1, 0, 0), (1, 0, 0),
        (0, -1, 0), (0, 1, 0),
        (0, 0, -1), (0, 0, 1),
    )
    for dx, dy, dz in directions:
        attachment_sites[
            (center + dx) % size,
            (center + dy) % size,
            (center + dz) % size,
        ] = True

    rng = np.random.default_rng(random_seed)
    max_radius = 0.0
    if frame_callback is not None:
        frame_callback(cluster, None)

    for walker_index in range(n_walkers):
        if start_mode == "random":
            x, y, z = _random_empty_site(cluster, rng)
        else:
            x, y, z = _sphere_site(center, max_radius + 1.0, size, cluster, rng)

        record_walker = frame_callback is not None and walker_index < n_animated_walkers
        if record_walker:
            frame_callback(cluster, (x, y, z))

        step_count = 0
        recorded_steps = 0
        while not attachment_sites[x, y, z]:
            dx, dy, dz = directions[int(rng.integers(6))]
            x = (x + dx) % size
            y = (y + dy) % size
            z = (z + dz) % size
            step_count += 1
            if (
                record_walker
                and step_count % frame_stride == 0
                and recorded_steps < max_frames_per_walker
            ):
                frame_callback(cluster, (x, y, z))
                recorded_steps += 1

        cluster[x, y, z] = True
        attachment_sites[x, y, z] = False
        for dx, dy, dz in directions:
            neighbor = ((x + dx) % size, (y + dy) % size, (z + dz) % size)
            if not cluster[neighbor]:
                attachment_sites[neighbor] = True

        dx = min(abs(x - center), size - abs(x - center))
        dy = min(abs(y - center), size - abs(y - center))
        dz = min(abs(z - center), size - abs(z - center))
        max_radius = max(max_radius, float(np.sqrt(dx * dx + dy * dy + dz * dz)))

        if frame_callback is not None and (
            (walker_index + 1) % attachment_stride == 0 or walker_index + 1 == n_walkers
        ):
            frame_callback(cluster, None)

    return cluster
