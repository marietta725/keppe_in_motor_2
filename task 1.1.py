"""
Task 1.1: Diffusion-limited aggregation on a periodic 2D grid.

Walkers start at uniformly chosen empty grid sites and attach when they
touch the growing cluster.
"""

from time import process_time

import matplotlib.pyplot as plt

from dla_core import simulate_dla


L = 200
N = 1000
RANDOM_SEED = 42


def main() -> None:
    start_cpu = process_time()
    cluster = simulate_dla(L, N, start_mode="random", random_seed=RANDOM_SEED)
    cpu_seconds = process_time() - start_cpu

    print(f"CPU time: {cpu_seconds:.3f} s")
    print(f"Particles in cluster: {int(cluster.sum())} (expected {N + 1})")

    plt.imshow(cluster, origin="lower", cmap="Greys", interpolation="nearest")
    plt.title(f"Diffusion-limited aggregation (L={L}, N={N})")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.tight_layout()
    plt.savefig("task_1.1_cluster.png", dpi=300, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()

