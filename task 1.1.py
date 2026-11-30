"""
Task 1.1: Diffusion-limited aggregation on a periodic 2D grid.

Create an (L+1) x (L+1) grid, place one seed particle at its center, and
release N random walkers from uniformly chosen empty grid sites. Each walker
takes random nearest-neighbor steps with periodic boundary conditions until
it touches the growing cluster, where it becomes a permanent particle.
"""

from time import process_time

import matplotlib.pyplot as plt
import numpy as np


L = 200
N = 1000
RANDOM_SEED = 42


def grow_cluster(
    L: int = L, n_walkers: int = N, random_seed: int | None = RANDOM_SEED
) -> np.ndarray:
    """Return a grid containing the seed and n_walkers attached particles."""
    size = L + 1
    cluster = np.zeros((size, size), dtype=bool)
    attachment_sites = np.zeros((size, size), dtype=bool)

    center = size // 2
    cluster[center, center] = True

    # Mark empty cells next to the seed as places where a walker can attach.
    attachment_sites[(center - 1) % size, center] = True
    attachment_sites[(center + 1) % size, center] = True
    attachment_sites[center, (center - 1) % size] = True
    attachment_sites[center, (center + 1) % size] = True

    rng = np.random.default_rng(random_seed)
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))

    for _ in range(n_walkers):
        # Rejection sampling gives every empty site the same chance to be chosen.
        while True:
            x = int(rng.integers(size))
            y = int(rng.integers(size))
            if not cluster[x, y]:
                break

        # A walker that starts next to the cluster attaches immediately.
        while not attachment_sites[x, y]:
            dx, dy = directions[int(rng.integers(4))]
            x = (x + dx) % size
            y = (y + dy) % size

        cluster[x, y] = True
        attachment_sites[x, y] = False

        # Add the newly exposed empty neighbors to the attachment frontier.
        neighbors = (
            ((x - 1) % size, y),
            ((x + 1) % size, y),
            (x, (y - 1) % size),
            (x, (y + 1) % size),
        )
        for nx, ny in neighbors:
            if not cluster[nx, ny]:
                attachment_sites[nx, ny] = True

    return cluster


def main() -> None:
    start_cpu = process_time()
    cluster = grow_cluster()
    cpu_seconds = process_time() - start_cpu

    print(f"CPU time: {cpu_seconds:.3f} s")
    print(f"Particles in cluster: {int(cluster.sum())} (expected {N + 1})")

    plt.imshow(cluster, origin="lower", cmap="Greys", interpolation="nearest")
    plt.title(f"Diffusion-limited aggregation (L={L}, N={N})")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
