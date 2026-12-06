"""
Task 1.2: Diffusion-limited aggregation with walkers launched from R+1.

Each walker starts near a random point on a circle one grid spacing beyond
the cluster's current maximum radius.
"""

from time import process_time

import matplotlib.pyplot as plt

from dla_core import simulate_dla


L = 200
N = 1000
RANDOM_SEED = 42


def main() -> None:
    start_cpu = process_time()
    cluster = simulate_dla(L, N, start_mode="circle", random_seed=RANDOM_SEED)
    cpu_seconds = process_time() - start_cpu

    print(f"CPU time: {cpu_seconds:.3f} s")
    print(f"Particles in cluster: {int(cluster.sum())} (expected {N + 1})")

    plt.imshow(cluster, origin="lower", cmap="Greys", interpolation="nearest")
    plt.title(f"DLA with R+1 launch circle (L={L}, N={N})")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.tight_layout()
    plt.savefig("task_1.2_cluster.png", dpi=300, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()
