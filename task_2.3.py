"""Task 2.3: Three-dimensional lattice DLA with two start strategies."""

from time import process_time

import matplotlib.pyplot as plt

from dla_core_3d import StartMode3D, simulate_dla_3d


L = 100
N = 1000
RANDOM_SEED = 42
START_MODES: tuple[StartMode3D, ...] = ("random", "sphere")


def plot_cluster(cluster, start_mode: StartMode3D) -> None:
    fig = plt.figure(figsize=(8, 7))
    axis = fig.add_subplot(111, projection="3d")
    axis.voxels(
        cluster,
        facecolors="orange",
        edgecolors="darkorange",
        linewidth=0.25,
    )
    axis.set_xlim(0, L + 1)
    axis.set_ylim(0, L + 1)
    axis.set_zlim(0, L + 1)
    axis.set_box_aspect((1, 1, 1))
    axis.set_xlabel("x")
    axis.set_ylabel("y")
    axis.set_zlabel("z")
    axis.set_title(f"3D DLA: {start_mode} starts (L={L}, N={N})")
    fig.tight_layout()
    fig.savefig(f"task_2.3_{start_mode}_start.png", dpi=250, bbox_inches="tight")


def main() -> None:
    for mode in START_MODES:
        start_cpu = process_time()
        cluster = simulate_dla_3d(
            L=L,
            n_walkers=N,
            start_mode=mode,
            random_seed=RANDOM_SEED,
        )
        cpu_seconds = process_time() - start_cpu
        print(f"{mode} starts: CPU time {cpu_seconds:.3f} s")
        print(f"Particles in cluster: {int(cluster.sum())} (expected {N + 1})")
        plot_cluster(cluster, mode)

    plt.show()


if __name__ == "__main__":
    main()
