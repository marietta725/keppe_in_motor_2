"""3D ensemble analysis for Task 2.3, analogous to Task 1.3."""

from time import process_time

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np

from dla_core_3d import StartMode3D, simulate_dla_3d


L = 100
N = 2000
M = 30
BOOTSTRAP_SAMPLES = 300
RANDOM_SEED = 42
START_MODES: tuple[StartMode3D, ...] = ("random", "sphere")
FPS = 3


def run_ensemble(start_mode: StartMode3D) -> tuple[np.ndarray, np.ndarray, float]:
    """Simulate M clusters and return them, their sum, and CPU time."""
    clusters = np.zeros((M, L + 1, L + 1, L + 1), dtype=bool)
    start_cpu = process_time()
    for run in range(M):
        clusters[run] = simulate_dla_3d(
            L=L,
            n_walkers=N,
            start_mode=start_mode,
            random_seed=RANDOM_SEED + run,
        )
        print(f"{start_mode} starts: cluster {run + 1}/{M} complete")
    cpu_seconds = process_time() - start_cpu
    return clusters, clusters.sum(axis=0, dtype=np.uint16), cpu_seconds


def radial_mass(accumulated: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Calculate cumulative mass inside periodic 3D spheres around the seed."""
    size = accumulated.shape[0]
    center = size // 2
    coords = np.arange(size)
    delta = np.abs(coords - center)
    periodic_delta = np.minimum(delta, size - delta)
    dx, dy, dz = np.meshgrid(
        periodic_delta, periodic_delta, periodic_delta, indexing="ij"
    )
    distance = np.sqrt(dx * dx + dy * dy + dz * dz)
    radii = np.arange(1, int(np.ceil(distance.max())) + 1)
    masses = np.array(
        [accumulated[distance <= radius].sum() for radius in radii], dtype=float
    )
    return radii.astype(float), masses


def fit_dimension(
    radii: np.ndarray, masses: np.ndarray, final_mass: float
) -> tuple[float, float, np.ndarray]:
    """Fit log(m)=intercept + Df*log(r) for m <= 0.8*m_final."""
    fit_mask = (masses > 0) & (masses <= 0.8 * final_mass)
    if np.count_nonzero(fit_mask) < 2:
        raise ValueError("Too few radial-mass points for a power-law fit")
    slope, intercept = np.polyfit(np.log(radii[fit_mask]), np.log(masses[fit_mask]), 1)
    return float(slope), float(intercept), fit_mask


def bootstrap_dimension(
    clusters: np.ndarray, rng: np.random.Generator
) -> np.ndarray:
    """Estimate uncertainty by resampling complete clusters with replacement."""
    dimensions = []
    final_mass = M * (N + 1)
    for _ in range(BOOTSTRAP_SAMPLES):
        indices = rng.integers(0, M, size=M)
        accumulated = clusters[indices].sum(axis=0, dtype=np.uint16)
        radii, masses = radial_mass(accumulated)
        try:
            dimension, _, _ = fit_dimension(radii, masses, final_mass)
        except ValueError:
            continue
        dimensions.append(dimension)
    if len(dimensions) < 2:
        raise ValueError("Not enough valid bootstrap fits to estimate uncertainty")
    return np.asarray(dimensions)


def save_z_slice_gif(accumulated: np.ndarray, start_mode: StartMode3D) -> None:
    """Save an XY heatmap animation with z increasing by one per frame."""
    fig, axis = plt.subplots(figsize=(6, 5))
    image = axis.imshow(
        accumulated[:, :, 0],
        origin="lower",
        cmap="magma",
        interpolation="nearest",
        vmin=0,
        vmax=max(1, int(accumulated.max())),
    )
    fig.colorbar(image, ax=axis, label="Clusters occupying cell")
    axis.set_xlabel("x")
    axis.set_ylabel("y")

    def update(z: int):
        image.set_data(accumulated[:, :, z])
        axis.set_title(f"{start_mode.capitalize()} starts: XY slice at z={z}")
        return (image,)

    animation = FuncAnimation(
        fig, update, frames=range(L + 1), interval=1000 / FPS, blit=False
    )
    path = f"task_2.3_{start_mode}_heatmap_z_slices.gif"
    animation.save(path, writer=PillowWriter(fps=FPS))
    plt.close(fig)
    print(f"Saved {path}")


def main() -> None:
    results = {}
    for mode in START_MODES:
        clusters, accumulated, cpu_seconds = run_ensemble(mode)
        radii, masses = radial_mass(accumulated)
        final_mass = M * (N + 1)
        dimension, intercept, fit_mask = fit_dimension(radii, masses, final_mass)
        bootstrap = bootstrap_dimension(
            clusters, np.random.default_rng(RANDOM_SEED + 100_000)
        )
        error = float(bootstrap.std(ddof=1))
        print(
            f"{mode:>6} starts: Df = {dimension:.3f} ± {error:.3f} "
            f"(bootstrap SD), CPU time = {cpu_seconds:.2f} s"
        )
        results[mode] = (radii, masses, dimension, intercept, fit_mask)
        save_z_slice_gif(accumulated, mode)

    fig, axis = plt.subplots(figsize=(7, 5), constrained_layout=True)
    for mode in START_MODES:
        radii, masses, dimension, intercept, fit_mask = results[mode]
        axis.loglog(radii, masses, "o-", markersize=3, label=f"{mode} starts")
        fit_radii = radii[fit_mask]
        axis.loglog(
            fit_radii,
            np.exp(intercept) * fit_radii**dimension,
            "--",
            label=f"{mode} fit: Df={dimension:.3f}",
        )
    axis.set_xlabel("Radius r")
    axis.set_ylabel("Mass m(r)")
    axis.set_title("3D radial mass and fitted fractal dimensions")
    axis.legend()
    fig.savefig("task_2.3_radial_mass_fit.png", dpi=300, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()
